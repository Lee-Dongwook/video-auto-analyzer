import { useTranslation } from "react-i18next";

export default function LanguageSwitcher() {
  const { i18n } = useTranslation();

  return (
    <select
      aria-label="Select language"
      value={i18n.resolvedLanguage ?? "en"}
      onChange={(event) => i18n.changeLanguage(event.target.value)}
      className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none transition hover:border-slate-400"
    >
      <option value="en">English</option>
      <option value="ko">한국어</option>
    </select>
  );
}
