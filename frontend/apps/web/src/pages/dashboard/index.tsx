import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";

import VideoUpload from "@/widgets/video-upload";

const statItems = [
  {
    key: "projects",
    icon: "folder",
  },
  {
    key: "videos",
    icon: "video",
  },
  {
    key: "executions",
    icon: "activity",
  },
] as const;

function DashboardPage() {
  const { t } = useTranslation();

  return (
    <div className="mx-auto w-full max-w-7xl space-y-10 pb-12">
      {/* Page Header */}
      <section className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-indigo-600">
            {t("dashboard.overview")}
          </p>

          <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">
            {t("dashboard.title")}
          </h1>

          <p className="mt-2 text-sm leading-6 text-slate-500">
            {t("dashboard.description")}
          </p>
        </div>

        <Link
          to="/app/projects"
          className="inline-flex w-fit items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
        >
          <span>{t("dashboard.viewProjects")}</span>
          <span aria-hidden="true">→</span>
        </Link>
      </section>

      {/* Stats */}
      <section className="grid gap-4 sm:grid-cols-3">
        {statItems.map((item) => (
          <div
            key={item.key}
            className="rounded-xl border border-slate-200 bg-white p-5 transition hover:border-slate-300"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium text-slate-500">
                {t(`dashboard.stats.${item.key}`)}
              </p>

              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-50 text-slate-500">
                {item.icon === "folder" && (
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    className="h-5 w-5"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  >
                    <path
                      d="M3 7.5A1.5 1.5 0 0 1 4.5 6H10l2 2h7.5A1.5 1.5 0 0 1 21 9.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                )}

                {item.icon === "video" && (
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    className="h-5 w-5"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  >
                    <rect x="3" y="5" width="18" height="14" rx="2" />
                    <path d="m10 9 5 3-5 3z" strokeLinejoin="round" />
                  </svg>
                )}

                {item.icon === "activity" && (
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    className="h-5 w-5"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  >
                    <path
                      d="M3 12h4l3-8 4 16 3-8h4"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                )}
              </div>
            </div>

            <p className="mt-5 text-3xl font-semibold tracking-tight text-slate-900">
              —
            </p>

            <p className="mt-1 text-xs text-slate-400">
              {t("dashboard.stats.pending")}
            </p>
          </div>
        ))}
      </section>

      {/* Main Workspace */}
      <section className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_300px]">
        {/* Upload */}
        <div className="min-w-0 space-y-5">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              {t("dashboard.createTitle")}
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              {t("dashboard.createDescription")}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <VideoUpload />
          </div>
        </div>

        {/* Side Panel */}
        <aside className="space-y-5">
          <div className="rounded-2xl border border-indigo-100 bg-indigo-50/50 p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white text-indigo-600 shadow-sm">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                className="h-5 w-5"
                stroke="currentColor"
                strokeWidth="1.8"
              >
                <path
                  d="M12 3v3m0 12v3M3 12h3m12 0h3M5.64 5.64l2.12 2.12m8.48 8.48 2.12 2.12m0-12.72-2.12 2.12m-8.48 8.48-2.12 2.12"
                  strokeLinecap="round"
                />
                <circle cx="12" cy="12" r="4" />
              </svg>
            </div>

            <h3 className="mt-5 font-semibold text-slate-900">
              {t("dashboard.aiTitle")}
            </h3>

            <p className="mt-2 text-sm leading-6 text-slate-600">
              {t("dashboard.aiDescription")}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6">
            <h3 className="font-semibold text-slate-900">
              {t("dashboard.workflowTitle")}
            </h3>

            <div className="mt-5 space-y-5">
              {["upload", "analysis", "editing", "render"].map(
                (step, index) => (
                  <div key={step} className="flex items-start gap-3">
                    <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-semibold text-slate-600">
                      {index + 1}
                    </div>

                    <div>
                      <p className="text-sm font-medium text-slate-800">
                        {t(`dashboard.workflow.${step}`)}
                      </p>
                      <p className="mt-1 text-xs leading-5 text-slate-400">
                        {t(`dashboard.workflow.${step}Description`)}
                      </p>
                    </div>
                  </div>
                ),
              )}
            </div>
          </div>
        </aside>
      </section>

      {/* Recent Activity */}
      <section className="space-y-5">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              {t("dashboard.recentTitle")}
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              {t("dashboard.recentDescription")}
            </p>
          </div>

          <Link
            to="/app/projects"
            className="text-sm font-medium text-indigo-600 transition hover:text-indigo-700"
          >
            {t("dashboard.viewAll")} →
          </Link>
        </div>

        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-14 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-slate-50 text-slate-400">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              className="h-6 w-6"
              stroke="currentColor"
              strokeWidth="1.7"
            >
              <rect x="3" y="4" width="18" height="16" rx="2" />
              <path d="M8 10h8M8 14h5" strokeLinecap="round" />
            </svg>
          </div>

          <h3 className="mt-4 text-sm font-semibold text-slate-900">
            {t("dashboard.emptyTitle")}
          </h3>

          <p className="mt-2 max-w-sm text-sm leading-6 text-slate-500">
            {t("dashboard.emptyDescription")}
          </p>
        </div>
      </section>
    </div>
  );
}

export default DashboardPage;
