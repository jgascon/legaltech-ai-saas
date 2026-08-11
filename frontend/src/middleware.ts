
import createMiddleware from 'next-intl/middleware';
import {routing} from './i18n/routing';

export default createMiddleware(routing);

export const config = {
  // Apply the middleware to all routes except static files or APIs.
  matcher: ['/', '/(es|en)/:path*']
};
