"use client";

import { useLocale } from "next-intl";
import { useRouter, usePathname } from "@/i18n/routing";

export default function LanguageSwitcher() {
  const locale = useLocale(); // Detecta el idioma actual (es o en)
  const router = useRouter();
  const pathname = usePathname();

  const handleLanguageChange = (newLocale: "es" | "en") => {
    // Redirige a la misma página pero cambiando el prefijo del idioma en la URL
    router.replace(pathname, { locale: newLocale });
  };

  return (
    <div className="flex items-center gap-1 bg-slate-900 border border-slate-800 p-1 rounded-lg shadow-sm">
      <button
        onClick={() => handleLanguageChange("es")}
        className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all ${
          locale === "es"
            ? "bg-violet-600 text-white shadow"
            : "text-slate-400 hover:text-white"
        }`}
      >
        🇪🇸 ESP
      </button>
      <button
        onClick={() => handleLanguageChange("en")}
        className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-all ${
          locale === "en"
            ? "bg-violet-600 text-white shadow"
            : "text-slate-400 hover:text-white"
        }`}
      >
        🇺🇸 ENG
      </button>
    </div>
  );
}
