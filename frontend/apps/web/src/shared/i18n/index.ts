import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en";
import ko from "./locales/ko";

const savedLanguage =
  typeof window !== "undefined" ? localStorage.getItem("app-language") : null;

const browserLanguage =
  typeof navigator !== "undefined" ? navigator.language : "ko";

const initialLanguage =
  savedLanguage === "ko" || savedLanguage === "en"
    ? savedLanguage
    : browserLanguage.toLowerCase().startsWith("ko")
      ? "ko"
      : "en";

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    ko: { translation: ko },
  },
  lng: initialLanguage,
  fallbackLng: "ko",
  supportedLngs: ["en", "ko"],
  interpolation: {
    escapeValue: false,
  },
  returnNull: false,
});

i18n.on("languageChanged", (language) => {
  if (typeof window !== "undefined") {
    localStorage.setItem("app-language", language);
  }
});

export default i18n;
