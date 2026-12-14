import type { Plugin, ViteDevServer } from "vite";
import { spawn, type ChildProcess } from "node:child_process";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

interface ManagedProcess {
  child: ChildProcess;
  pid: number | null;
  exited: boolean;
}

interface LogEntry {
  id: string;
  timestamp: string;
  service: string;
  message: string;
  type: "info" | "error";
}

const PROJECT_ROOT = resolve(
  fileURLToPath(new URL("../../../../", import.meta.url)),
);

const SERVICES = {
  backend: {
    label: "FastAPI Backend",
    command: "uv",
    args: [
      "run",
      "uvicorn",
      "app.main:app",
      "--app-dir",
      "backend",
      "--host",
      "127.0.0.1",
      "--port",
      "8000",
    ],
  },
} as const;

type ServiceId = keyof typeof SERVICES;

export function localDevController(): Plugin {
  const processes = new Map<ServiceId, ManagedProcess>();
  const logs: LogEntry[] = [];

  function addLog(
    service: string,
    message: string,
    type: "info" | "error" = "info",
  ) {
    logs.push({
      id: `${Date.now()}-${Math.random()}`,
      timestamp: new Date().toISOString(),
      service,
      message: message.trim(),
      type,
    });

    if (logs.length > 500) logs.shift();
  }

  function statusOf(service: ServiceId) {
    const process = processes.get(service);
    return process && !process.exited ? "running" : "stopped";
  }

  function serviceInfo(service: ServiceId) {
    const process = processes.get(service);

    return {
      id: service,
      label: SERVICES[service].label,
      status: statusOf(service),
      pid: process && !process.exited ? process.pid : null,
    };
  }

  function startService(service: ServiceId) {
    if (statusOf(service) === "running") {
      return serviceInfo(service);
    }

    const definition = SERVICES[service];

    const child = spawn(definition.command, definition.args, {
      cwd: PROJECT_ROOT,
      shell: false,
      stdio: ["ignore", "pipe", "pipe"],
      env: {
        ...process.env,
        PYTHONUNBUFFERED: "1",
      },
    });

    const managed: ManagedProcess = {
      child,
      pid: child.pid ?? null,
      exited: false,
    };

    processes.set(service, managed);

    child.stdout?.on("data", (data: Buffer) => {
      addLog(service, data.toString());
    });

    child.stderr?.on("data", (data: Buffer) => {
      addLog(service, data.toString(), "error");
    });

    child.on("error", (error) => {
      managed.exited = true;
      addLog(service, error.message, "error");
    });

    child.on("exit", (code, signal) => {
      managed.exited = true;
      addLog(
        service,
        `Process exited: code=${code}, signal=${signal}`,
        code === 0 ? "info" : "error",
      );
    });

    addLog(service, `Started with PID ${child.pid}`);
    return serviceInfo(service);
  }

  async function stopService(service: ServiceId) {
    const managed = processes.get(service);

    if (!managed || managed.exited) {
      return serviceInfo(service);
    }

    const { child } = managed;

    await new Promise<void>((resolveStop) => {
      const timeout = setTimeout(() => {
        if (!managed.exited) child.kill("SIGKILL");
      }, 5000);

      child.once("exit", () => {
        clearTimeout(timeout);
        resolveStop();
      });

      child.kill("SIGTERM");
    });

    return serviceInfo(service);
  }

  async function stopAll() {
    await Promise.all(
      Object.keys(SERVICES).map((id) => stopService(id as ServiceId)),
    );
  }

  function sendJson(res: any, status: number, data: unknown) {
    res.statusCode = status;
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.setHeader("Cache-Control", "no-store");
    res.end(JSON.stringify(data));
  }

  function isAllowedRequest(req: any) {
    const host = req.headers.host;

    if (host !== "localhost:5173" && host !== "127.0.0.1:5173") {
      return false;
    }

    const origin = req.headers.origin;

    if (!origin) {
      return req.headers["sec-fetch-site"] === "same-origin";
    }

    try {
      const parsed = new URL(origin);

      return (
        ["localhost", "127.0.0.1"].includes(parsed.hostname) &&
        parsed.port === "5173"
      );
    } catch {
      return false;
    }
  }

  return {
    name: "local-dev-controller",

    apply: "serve",

    configureServer(server: ViteDevServer) {
      server.middlewares.use(async (req, res, next) => {
        const url = new URL(req.url ?? "/", "http://localhost");

        if (!url.pathname.startsWith("/__dev/api/")) {
          return next();
        }

        if (!isAllowedRequest(req)) {
          return sendJson(res, 403, { error: "Forbidden" });
        }

        if (req.method !== "GET" && req.method !== "POST") {
          return sendJson(res, 405, { error: "Method not allowed" });
        }

        try {
          if (req.method === "GET" && url.pathname === "/__dev/api/status") {
            return sendJson(res, 200, {
              services: Object.keys(SERVICES).map((id) =>
                serviceInfo(id as ServiceId),
              ),
            });
          }

          if (req.method === "GET" && url.pathname === "/__dev/api/logs") {
            return sendJson(res, 200, {
              logs: logs.slice(-100),
            });
          }

          const match = url.pathname.match(
            /^\/__dev\/api\/services\/([a-z]+)\/(start|stop|restart)$/,
          );

          if (req.method === "POST" && match) {
            const [, rawService, action] = match;

            if (!(rawService in SERVICES)) {
              return sendJson(res, 404, { error: "Unknown service" });
            }

            const service = rawService as ServiceId;

            let result;

            if (action === "start") {
              result = startService(service);
            } else if (action === "stop") {
              result = await stopService(service);
            } else {
              await stopService(service);
              result = startService(service);
            }

            return sendJson(res, 200, { service: result });
          }

          return sendJson(res, 404, { error: "Not found" });
        } catch (error) {
          return sendJson(res, 500, {
            error: error instanceof Error ? error.message : "Internal error",
          });
        }
      });

      server.httpServer?.once("close", () => {
        void stopAll();
      });
    },
  };
}
