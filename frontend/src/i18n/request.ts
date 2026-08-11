import { getRequestConfig } from 'next-intl/server';
import { routing } from './routing';

export default getRequestConfig(async ({ requestLocale }) => {
  // 1. Next.js 15/16 requires waiting for (await) to the solving of requestLocale
  const locale = await requestLocale;

  // 2. If the language is not supported in our routing, we use the default.
  if (!locale || !routing.locales.includes(locale as any)) {
    return {
      locale: routing.defaultLocale,
      messages: (await import(`../../messages/${routing.defaultLocale}.json`)).default
    };
  }

  // 3. We return both the resolved locale and its corresponding messages
  return {
    locale,
    messages: (await import(`../../messages/${locale}.json`)).default
  };
});
