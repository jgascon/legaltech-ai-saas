import createNextIntlPlugin from 'next-intl/plugin';

const withNextIntl = createNextIntlPlugin();

/** @type {import('next').NextConfig} */
const nextConfig = {
  // Tus configuraciones previas si las hubiera
};

export default withNextIntl(nextConfig);
