
import {defineRouting} from 'next-intl/routing';
import {createNavigation} from 'next-intl/navigation';

export const routing = defineRouting({
  locales: ['es', 'en'], // Supported languages
  defaultLocale: 'en'     // Default language
});

export const {Link, redirect, usePathname, useRouter} = createNavigation(routing);
