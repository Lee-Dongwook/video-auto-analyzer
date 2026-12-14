import { Link } from "react-router-dom";

const features = [
  {
    number: "01",
    title: "Video Intelligence",
    description:
      "Understand your footage with AI-powered scene detection, visual analysis and audio transcription.",
  },
  {
    number: "02",
    title: "AI Production Planning",
    description:
      "Turn video insights into structured editing plans and production-ready timelines.",
  },
  {
    number: "03",
    title: "Rendering & Export",
    description:
      "Transform your timeline into finished videos ready for your publishing workflow.",
  },
];

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-white text-slate-950">
      {/* Navigation */}
      <header className="border-b border-slate-100">
        <nav className="mx-auto flex h-20 max-w-7xl items-center justify-between px-6">
          <Link to="/" className="text-xl font-bold tracking-tight">
            FRAME<span className="text-indigo-600">.</span>
          </Link>

          <div className="hidden items-center gap-9 text-sm font-medium text-slate-600 md:flex">
            <a href="#features" className="transition hover:text-slate-950">
              Features
            </a>
            <a href="#workflow" className="transition hover:text-slate-950">
              Workflow
            </a>
            <a href="#about" className="transition hover:text-slate-950">
              About
            </a>
          </div>

          <div className="flex items-center gap-4">
            <Link
              to="/app"
              className="hidden text-sm font-medium text-slate-600 hover:text-slate-950 sm:block"
            >
              Open workspace
            </Link>
            <Link
              to="/app"
              className="rounded-lg bg-slate-950 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-600"
            >
              Get started
            </Link>
          </div>
        </nav>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-7xl px-6 pb-24 pt-24 md:pb-32 md:pt-32">
        <div className="mx-auto max-w-4xl text-center">
          <div className="mb-8 inline-flex items-center gap-2 rounded-full border border-indigo-100 bg-indigo-50 px-4 py-2 text-xs font-semibold text-indigo-700">
            <span className="h-2 w-2 rounded-full bg-indigo-500" />
            AI-POWERED VIDEO PRODUCTION
          </div>

          <h1 className="text-5xl font-bold leading-[1.12] tracking-tight md:text-7xl">
            From raw footage
            <br />
            to <span className="text-indigo-600">ready-to-publish.</span>
          </h1>

          <p className="mx-auto mt-8 max-w-2xl text-base leading-8 text-slate-500 md:text-lg">
            Your complete AI video production workspace. Analyze footage, create
            intelligent editing plans, and render your next video — all in one
            place.
          </p>

          <div className="mt-10 flex flex-col justify-center gap-3 sm:flex-row">
            <Link
              to="/app"
              className="rounded-xl bg-indigo-600 px-8 py-4 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition hover:-translate-y-0.5 hover:bg-indigo-700"
            >
              Start creating →
            </Link>
            <a
              href="#workflow"
              className="rounded-xl border border-slate-200 px-8 py-4 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
            >
              Explore workflow
            </a>
          </div>
        </div>

        {/* Product Preview */}
        <div className="mx-auto mt-20 max-w-6xl">
          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-slate-950 shadow-2xl shadow-slate-300/50">
            <div className="flex h-12 items-center gap-2 border-b border-white/10 px-5">
              <span className="h-2.5 w-2.5 rounded-full bg-red-400" />
              <span className="h-2.5 w-2.5 rounded-full bg-yellow-400" />
              <span className="h-2.5 w-2.5 rounded-full bg-green-400" />
              <span className="ml-4 text-xs text-slate-400">
                FRAME / Production Studio
              </span>
            </div>

            <div className="grid min-h-[340px] md:grid-cols-[200px_1fr]">
              <aside className="hidden border-r border-white/10 p-5 md:block">
                <p className="mb-6 text-xs font-semibold text-slate-500">
                  WORKSPACE
                </p>
                {[
                  "Overview",
                  "Video Analysis",
                  "Editing Plan",
                  "Timeline",
                  "Export",
                ].map((item, index) => (
                  <div
                    key={item}
                    className={`mb-2 rounded-lg px-3 py-2.5 text-sm ${
                      index === 2
                        ? "bg-indigo-500/20 text-indigo-300"
                        : "text-slate-400"
                    }`}
                  >
                    {item}
                  </div>
                ))}
              </aside>

              <div className="p-6 md:p-9">
                <div className="mb-8 flex items-center justify-between">
                  <div>
                    <p className="text-xs text-slate-500">YOUR PROJECT</p>
                    <h3 className="mt-2 text-xl font-semibold text-white">
                      Summer Campaign
                    </h3>
                  </div>
                  <span className="rounded-full bg-green-400/10 px-3 py-1.5 text-xs text-green-400">
                    Production ready
                  </span>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-xl border border-white/10 bg-white/[0.04] p-5">
                    <p className="text-xs text-slate-500">VIDEO INTELLIGENCE</p>
                    <p className="mt-3 text-2xl font-semibold text-white">
                      24 <span className="text-sm text-slate-400">Scenes</span>
                    </p>
                    <div className="mt-4 h-1.5 overflow-hidden rounded-full bg-white/10">
                      <div className="h-full w-full rounded-full bg-indigo-500" />
                    </div>
                    <p className="mt-2 text-xs text-slate-500">
                      Scene analysis completed
                    </p>
                  </div>

                  <div className="rounded-xl border border-white/10 bg-white/[0.04] p-5">
                    <p className="text-xs text-slate-500">AI EDITING PLAN</p>
                    <p className="mt-3 text-2xl font-semibold text-white">
                      00:58
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      Target video duration
                    </p>
                    <div className="mt-4 flex gap-1">
                      {[30, 60, 45, 85, 55, 75, 40, 65].map((height, i) => (
                        <div
                          key={i}
                          className="flex-1 rounded-sm bg-indigo-500"
                          style={{ height: `${height}px` }}
                        />
                      ))}
                    </div>
                  </div>
                </div>

                <div className="mt-4 rounded-xl border border-white/10 bg-white/[0.04] p-5">
                  <div className="mb-4 flex justify-between">
                    <p className="text-xs text-slate-400">
                      PRODUCTION TIMELINE
                    </p>
                    <p className="text-xs text-indigo-300">Preview</p>
                  </div>
                  <div className="flex gap-1">
                    {["w-1/5", "w-1/4", "w-1/6", "w-1/4", "w-1/5"].map(
                      (width, i) => (
                        <div
                          key={i}
                          className={`${width} h-12 rounded-md ${
                            i % 2 === 0
                              ? "bg-indigo-500/60"
                              : "bg-violet-500/60"
                          }`}
                        />
                      ),
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
          <p className="mt-4 text-center text-xs text-slate-400">
            A unified workspace for the entire video production process.
          </p>
        </div>
      </section>

      {/* Workflow */}
      <section
        id="workflow"
        className="border-y border-slate-100 bg-slate-50 py-24"
      >
        <div className="mx-auto max-w-7xl px-6">
          <div className="max-w-2xl">
            <p className="text-xs font-bold tracking-[0.2em] text-indigo-600">
              HOW IT WORKS
            </p>
            <h2 className="mt-5 text-3xl font-bold tracking-tight md:text-5xl">
              One workflow.
              <br />
              Three powerful stages.
            </h2>
            <p className="mt-5 leading-7 text-slate-500">
              From the first upload to the final export, every step is connected
              in one intelligent production pipeline.
            </p>
          </div>

          <div className="mt-16 grid gap-6 md:grid-cols-3">
            {[
              {
                number: "01",
                title: "Upload & Analyze",
                description:
                  "Upload your footage and let AI understand scenes, visuals, audio and context.",
              },
              {
                number: "02",
                title: "Plan & Edit",
                description:
                  "Generate an editing strategy and turn it into a structured production timeline.",
              },
              {
                number: "03",
                title: "Render & Export",
                description:
                  "Render your production timeline and prepare the finished video for publishing.",
              },
            ].map((step) => (
              <article
                key={step.number}
                className="rounded-2xl border border-slate-200 bg-white p-8"
              >
                <p className="text-sm font-bold text-indigo-600">
                  {step.number}
                </p>
                <h3 className="mt-8 text-xl font-bold">{step.title}</h3>
                <p className="mt-4 text-sm leading-7 text-slate-500">
                  {step.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-7xl px-6 py-24">
        <div className="text-center">
          <p className="text-xs font-bold tracking-[0.2em] text-indigo-600">
            BUILT FOR CREATORS
          </p>
          <h2 className="mt-5 text-3xl font-bold tracking-tight md:text-5xl">
            Everything you need to produce.
          </h2>
        </div>

        <div className="mt-16 grid gap-10 md:grid-cols-3">
          {features.map((feature) => (
            <article key={feature.number}>
              <p className="text-sm font-bold text-indigo-600">
                {feature.number}
              </p>
              <h3 className="mt-5 text-xl font-bold">{feature.title}</h3>
              <p className="mt-4 text-sm leading-7 text-slate-500">
                {feature.description}
              </p>
            </article>
          ))}
        </div>
      </section>

      {/* Final CTA */}
      <section id="about" className="px-6 pb-24">
        <div className="mx-auto max-w-7xl rounded-3xl bg-slate-950 px-8 py-20 text-center text-white md:py-28">
          <p className="text-xs font-bold tracking-[0.2em] text-indigo-300">
            YOUR NEXT VIDEO STARTS HERE
          </p>
          <h2 className="mx-auto mt-6 max-w-3xl text-3xl font-bold tracking-tight md:text-5xl">
            Make more than videos.
            <br />
            Build your production workflow.
          </h2>
          <Link
            to="/app"
            className="mt-10 inline-flex rounded-xl bg-white px-8 py-4 text-sm font-bold text-slate-950 transition hover:bg-indigo-100"
          >
            Open your workspace →
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-100">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-6 py-8 text-sm text-slate-400 sm:flex-row sm:items-center sm:justify-between">
          <span className="font-bold tracking-tight text-slate-900">
            FRAME.
          </span>
          <span>AI-powered video production platform.</span>
          <span>© 2026 FRAME. All rights reserved.</span>
        </div>
      </footer>
    </main>
  );
}
