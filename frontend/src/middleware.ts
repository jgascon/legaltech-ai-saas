
import createMiddleware from 'next-intl/middleware';
import {routing} from './i18n/routing';

export default createMiddleware(routing);

export const config = {
  // Aplica el middleware a todas las rutas excepto archivos estáticos o APIs
  matcher: ['/', '/(es|en)/:path*']
};
