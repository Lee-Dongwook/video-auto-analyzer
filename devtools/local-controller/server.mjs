import http from "node:http";
import { spawn } from "node:child_process";

const HOST = "127.0.0.1";
const PORT = 4174;

const ALLOWED_ORIGINS = new Set([
  "http://localhost:5173",
  "http://127.0.0.1:5173",
]);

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
    cwd: process.cwd(),
  },
};

const processes = new Map();
const logs = [];

function addLog(service, message, type = "info") {
  const entry = {
    id: `${Date.now()}-${Math.random()}`,
    timestamp: new Date().toISOString(),
    service,
    message: String(message).trim(),
    type,
  };

  logs.push(entry);

  if (logs.length > 500) {
    logs.shift();
  }

  console.log(`[${service}] ${entry.message}`);
}

function getStatus(service) {
  const processInfo = processes.get(service);

  if (!processInfo) {
    return "stopped";
  }

  if (processInfo.exited) {
    return "stopped";
  }

  return "running";
}

function getServiceInfo(service) {
  const definition = SERVICES[service];

  if (!definition) {
    return null;
  }

  const processInfo = processes.get(service);

  return {
    id: service,
    label: definition.label,
    status: getStatus(service),
    pid: processInfo?.pid ?? null,
  };
}

function startService(service) {
  const definition = SERVICES[service];

  if (!definition) {
    throw new Error("Unknown service");
  }

  if (getStatus(service) === "running") {
    return getServiceInfo(service);
  }

  const child = spawn(definition.command, definition.args, {
    cwd: definition.cwd,
    shell: false,
    stdio: ["ignore", "pipe", "pipe"],
    env: {
      ...process.env,
      PYTHONUNBUFFERED: "1",
    },
  });

  const processInfo = {
    child,
    pid: child.pid,
    exited: false,
  };

  processes.set(service, processInfo);

  child.stdout.on("data", (data) => {
    addLog(service, data.toString(), "info");
  });

  child.stderr.on("data", (data) => {
    addLog(service, data.toString(), "error");
  });

  child.on("error", (error) => {
    processInfo.exited = true;
    addLog(service, error.message, "error");
  });

  child.on("exit", (code, signal) => {
    processInfo.exited = true;
    addLog(
      service,
      `Process exited. code=${code}, signal=${signal}`,
      code === 0 ? "info" : "error",
    );
  });

  addLog(service, `Starting process. PID=${child.pid}`);

  return getServiceInfo(service);
}

async function stopService(service) {
  const processInfo = processes.get(service);

  if (!processInfo || processInfo.exited) {
    return getServiceInfo(service);
  }

  const child = processInfo.child;

  child.kill("SIGTERM");

  await new Promise((resolve) => {
    const timeout = setTimeout(() => {
      if (!processInfo.exited) {
        child.kill("SIGKILL");
      }
      resolve();
    }, 5000);

    child.once("exit", () => {
      clearTimeout(timeout);
      resolve();
    });
  });

  return getServiceInfo(service);
}

function sendJson(response, statusCode, data) {
  response.writeHead(statusCode, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });

  response.end(JSON.stringify(data));
}

const server = http.createServer(async (request, response) => {
  const origin = request.headers.origin;
  const host = request.headers.host;

  if (host !== `${HOST}:${PORT}` || !origin || !ALLOWED_ORIGINS.has(origin)) {
    return sendJson(response, 403, {
      error: "Forbidden",
    });
  }

  response.setHeader("Access-Control-Allow-Origin", origin);
  response.setHeader("Vary", "Origin");
  response.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  response.setHeader("Access-Control-Allow-Headers", "Content-Type");

  if (request.method === "OPTIONS") {
    response.writeHead(204);
    return response.end();
  }

  const url = new URL(request.url, `http://${HOST}:${PORT}`);

  try {
    if (request.method === "GET" && url.pathname === "/api/status") {
      return sendJson(response, 200, {
        services: Object.keys(SERVICES).map(getServiceInfo),
      });
    }

    if (request.method === "GET" && url.pathname === "/api/logs") {
      return sendJson(response, 200, {
        logs: logs.slice(-100),
      });
    }

    const match = url.pathname.match(
      /^\/api\/services\/([a-z-]+)\/(start|stop|restart)$/,
    );

    if (request.method === "POST" && match) {
      const [, service, action] = match;

      if (!SERVICES[service]) {
        return sendJson(response, 404, {
          error: "Unknown service",
        });
      }

      let result;

      if (action === "start") {
        result = startService(service);
      }

      if (action === "stop") {
        result = await stopService(service);
      }

      if (action === "restart") {
        await stopService(service);
        result = startService(service);
      }

      return sendJson(response, 200, {
        service: result,
      });
    }

    return sendJson(response, 404, {
      error: "Not found",
    });
  } catch (error) {
    return sendJson(response, 500, {
      error: error instanceof Error ? error.message : "Internal error",
    });
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Local Controller listening on http://${HOST}:${PORT}`);
});

function shutdown() {
  for (const [service, processInfo] of processes) {
    if (!processInfo.exited) {
      addLog(service, "Controller shutting down");
      processInfo.child.kill("SIGTERM");
    }
  }

  server.close(() => process.exit(0));
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
