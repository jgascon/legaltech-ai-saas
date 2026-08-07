import { getRequestConfig } from 'next-intl/server';
import { routing } from './routing';

export default getRequestConfig(async ({ requestLocale }) => {
  // 1. Next.js 15/16 requiere esperar (await) a que el requestLocale se resuelva
  const locale = await requestLocale;

  // 2. Si el idioma no está soportado en nuestro enrutamiento, usamos el por defecto
  if (!locale || !routing.locales.includes(locale as any)) {
    return {
      locale: routing.defaultLocale,
      messages: (await import(`../../messages/${routing.defaultLocale}.json`)).default
    };
  }

  // 3. Devolvemos tanto el locale resuelto como sus mensajes correspondientes
  return {
    locale,
    messages: (await import(`../../messages/${locale}.json`)).default
  };
});
