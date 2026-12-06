import VideoUpload from "@/widgets/video-upload";

function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-8">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Dashboard</h2>

        <p className="mt-2 text-sm text-zinc-400">
          Manage your AI-powered video production workflow.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        {[
          { label: "Projects", value: "—" },
          { label: "Videos", value: "—" },
          { label: "Executions", value: "—" },
        ].map((item) => (
          <div
            key={item.label}
            className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5"
          >
            <p className="text-sm text-zinc-400">{item.label}</p>

            <p className="mt-3 text-3xl font-semibold">{item.value}</p>
          </div>
        ))}
      </section>

      <section className="max-w-2xl">
        <VideoUpload />
      </section>
    </div>
  );
}

export default DashboardPage;
