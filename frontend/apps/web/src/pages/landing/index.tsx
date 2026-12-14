import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import LanguageSwitcher from "@/shared/ui/language-switcher";

export default function LandingPage() {
  const { t } = useTranslation();

  return (
    <main className="min-h-screen bg-white text-slate-950">
      <header className="border-b border-slate-100">
        <nav className="mx-auto flex h-20 max-w-7xl items-center justify-between px-6">
          <Link to="/" className="text-xl font-bold">
            FRAME<span className="text-indigo-600">.</span>
          </Link>

          <div className="flex items-center gap-4">
            <LanguageSwitcher />
            <Link
              to="/app"
              className="rounded-lg bg-slate-950 px-5 py-2.5 text-sm font-semibold text-white"
            >
              {t("common.getStarted")}
            </Link>
          </div>
        </nav>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-32 text-center">
        <p className="mb-8 text-xs font-bold tracking-widest text-indigo-600">
          {t("landing.badge")}
        </p>

        <h1 className="text-5xl font-bold leading-tight md:text-7xl">
          {t("landing.heroTitle")}
          <br />
          <span className="text-indigo-600">{t("landing.heroHighlight")}</span>
        </h1>

        <p className="mx-auto mt-8 max-w-2xl text-lg leading-8 text-slate-500">
          {t("landing.heroDescription")}
        </p>

        <Link
          to="/app"
          className="mt-10 inline-flex rounded-xl bg-indigo-600 px-8 py-4 font-semibold text-white"
        >
          {t("common.startCreating")}
        </Link>
      </section>
    </main>
  );
}
