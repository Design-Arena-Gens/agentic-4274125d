"use client";

import { useEffect } from "react";
import i18next from "i18next";
import { I18nextProvider } from "react-i18next";
import resources from "../lib/i18n";

export function I18nProvider({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    if (!i18next.isInitialized) {
      void i18next.init({
        resources,
        lng: "en",
        fallbackLng: "en",
        interpolation: { escapeValue: false },
      });
    }
  }, []);

  return <I18nextProvider i18n={i18next}>{children}</I18nextProvider>;
}
