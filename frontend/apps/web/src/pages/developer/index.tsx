import { useCallback, useEffect, useState } from "react";
import {
  developerApi,
  type DeveloperLog,
  type DeveloperService,
} from "@/entities/developer/api";
import { HealthStatus } from "@/shared/components/health-status";

function DeveloperPage() {
  const [services, setServices] = useState<DeveloperService[]>([]);
  const [logs, setLogs] = useState<DeveloperLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [statusResult, logResult] = await Promise.all([
        developerApi.getStatus(),
        developerApi.getLogs(),
      ]);

      setServices(statusResult.services);
      setLogs(logResult.logs);
      setError("");
    } catch {
      setError("Local Controller에 연결할 수 없습니다.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();

    const interval = window.setInterval(() => {
      void refresh();
    }, 2000);

    return () => window.clearInterval(interval);
  }, [refresh]);

  async function handleAction(
    service: string,
    action: "start" | "stop" | "restart",
  ) {
    setBusy(service);
    setError("");

    try {
      await developerApi[action](service);
      await refresh();
    } catch (error) {
      setError(error instanceof Error ? error.message : "Action failed");
    } finally {
      setBusy(null);
    }
  }

  return (
    <main className="mx-auto max-w-7xl space-y-8 pb-12">
      <header>
        <div className="flex items-center gap-2">
          <span className="rounded-md bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700">
            DEVELOPMENT ONLY
          </span>
        </div>

        <h1 className="mt-3 text-3xl font-bold tracking-tight text-slate-900">
          Developer Console
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Manage local development services and inspect their runtime logs.
        </p>
      </header>

      {error && (
        <div
          role="alert"
          className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          {error}
        </div>
      )}

      <section className="space-y-4">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">
            Local services
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Start and manage your local application services.
          </p>
        </div>

        {loading && services.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
            Checking local services...
          </div>
        ) : services.length === 0 ? (
          <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
            No service information available.
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {services.map((service) => {
              const running = service.status === "running";
              const isBusy = busy === service.id;

              return (
                <article
                  key={service.id}
                  className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="font-semibold text-slate-900">
                        {service.label}
                      </h3>
                      <p className="mt-1 text-xs text-slate-400">
                        Service ID: {service.id}
                      </p>
                    </div>

                    <span
                      className={[
                        "rounded-full px-3 py-1 text-xs font-semibold",
                        running
                          ? "bg-green-50 text-green-700"
                          : "bg-slate-100 text-slate-500",
                      ].join(" ")}
                    >
                      {running ? "Running" : "Stopped"}
                    </span>
                  </div>

                  <div className="mt-6 rounded-lg bg-slate-50 px-4 py-3">
                    <p className="text-xs text-slate-400">Process ID</p>
                    <p className="mt-1 font-mono text-sm text-slate-700">
                      {service.pid ?? "—"}
                    </p>
                  </div>

                  <div className="mt-5 flex flex-wrap gap-2">
                    <button
                      type="button"
                      disabled={running || isBusy}
                      onClick={() => handleAction(service.id, "start")}
                      className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400"
                    >
                      Start
                    </button>

                    <button
                      type="button"
                      disabled={!running || isBusy}
                      onClick={() => handleAction(service.id, "stop")}
                      className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:text-slate-300"
                    >
                      Stop
                    </button>

                    <button
                      type="button"
                      disabled={isBusy}
                      onClick={() => handleAction(service.id, "restart")}
                      className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:text-slate-300"
                    >
                      Restart
                    </button>
                  </div>

                  {isBusy && (
                    <p className="mt-3 text-xs text-indigo-600">
                      Processing service action...
                    </p>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </section>

      <HealthStatus />

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
          <div>
            <h2 className="font-semibold text-slate-900">Service Logs</h2>
            <p className="mt-1 text-xs text-slate-400">
              Latest 100 log entries · Refreshes every 2 seconds
            </p>
          </div>

          <button
            type="button"
            onClick={() => void refresh()}
            className="rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-50"
          >
            Refresh
          </button>
        </div>

        <div className="max-h-105 space-y-2 overflow-y-auto bg-slate-950 p-5 font-mono text-xs">
          {logs.length === 0 ? (
            <p className="text-slate-500">No logs available.</p>
          ) : (
            logs.map((log) => (
              <div key={log.id} className="flex gap-3">
                <span className="shrink-0 text-slate-500">
                  {new Date(log.timestamp).toLocaleTimeString()}
                </span>

                <span className="shrink-0 text-indigo-300">
                  [{log.service}]
                </span>

                <span
                  className={
                    log.type === "error"
                      ? "whitespace-pre-wrap break-all text-red-300"
                      : "whitespace-pre-wrap break-all text-green-300"
                  }
                >
                  {log.message}
                </span>
              </div>
            ))
          )}
        </div>
      </section>
    </main>
  );
}

export default DeveloperPage;
