function ProjectsPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Projects</h2>
        <p className="mt-2 text-sm text-zinc-400">
          Organize your video production projects.
        </p>
      </section>

      <div className="rounded-xl border border-dashed border-zinc-700 p-12 text-center">
        <p className="font-medium text-zinc-300">No projects yet</p>
        <p className="mt-2 text-sm text-zinc-500">
          Project management API is not available yet.
        </p>
      </div>
    </div>
  );
}

export default ProjectsPage;
