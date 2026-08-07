
import {defineRouting} from 'next-intl/routing';
import {createNavigation} from 'next-intl/navigation';

export const routing = defineRouting({
  locales: ['es', 'en'], // Idiomas soportados
  defaultLocale: 'es'     // Idioma por defecto
});

export const {Link, redirect, usePathname, useRouter} = createNavigation(routing);
