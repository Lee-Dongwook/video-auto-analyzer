import {
  useLivenessQuery,
  useReadinessQuery,
} from "../api/hooks/use-health-queries";

function StatusIndicator({ label, ready }: { label: string; ready: boolean }) {
  return (
    <div className="flex items-center justify-between py-2">
      <span className="text-sm text-zinc-600">{label}</span>

      <span
        className={`flex items-center gap-2 text-sm font-medium ${
          ready ? "text-emerald-600" : "text-red-600"
        }`}
      >
        <span
          className={`h-2 w-2 rounded-full ${
            ready ? "bg-emerald-500" : "bg-red-500"
          }`}
        />
        {ready ? "Ready" : "Unavailable"}
      </span>
    </div>
  );
}

export function HealthStatus() {
  const liveness = useLivenessQuery();
  const readiness = useReadinessQuery();

  const isLoading = liveness.isPending || readiness.isPending;

  if (isLoading) {
    return (
      <div className="rounded-xl border border-zinc-200 p-4">
        <p className="text-sm text-zinc-500">
          Checking development environment...
        </p>
      </div>
    );
  }

  const backendReady = liveness.data?.status === "ok";

  const checks = readiness.data?.checks;

  return (
    <section className="rounded-xl border border-zinc-200 bg-white p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-semibold text-zinc-900">Development Environment</h3>

        <span className="text-xs text-zinc-500">Auto refresh · 10s</span>
      </div>

      <StatusIndicator label="Backend API" ready={backendReady} />

      <div className="border-t border-zinc-100">
        <StatusIndicator label="FFmpeg" ready={checks?.ffmpeg === true} />
        <StatusIndicator label="FFprobe" ready={checks?.ffprobe === true} />
      </div>

      <div className="mt-3 border-t border-zinc-100 pt-3">
        <p
          className={`text-sm font-medium ${
            readiness.data?.status === "ready"
              ? "text-emerald-600"
              : "text-amber-600"
          }`}
        >
          {readiness.data?.status === "ready"
            ? "Environment is ready"
            : "Environment is not ready"}
        </p>
      </div>
    </section>
  );
}
