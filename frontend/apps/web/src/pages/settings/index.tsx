function SettingsPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Settings</h2>
        <p className="mt-2 text-sm text-zinc-400">
          Configure your application environment.
        </p>
      </section>

      <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-6">
        <h3 className="font-semibold">API Configuration</h3>
        <p className="mt-2 text-sm text-zinc-400">API Base URL</p>
        <p className="mt-1 font-mono text-sm text-zinc-300">
          {import.meta.env.VITE_API_BASE_URL}
        </p>
      </div>
    </div>
  );
}

export default SettingsPage;
