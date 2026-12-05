import type { NextConfig } from "next";
import path from "path";
import os from "node:os";
import createNextIntlPlugin from "next-intl/plugin";
import { resolveAllowedDevOrigins } from "./src/lib/dev-origins";
import { maxUploadBytes } from "./src/lib/upload-limit";

const withNextIntl = createNextIntlPlugin("./src/i18n/request.ts");

const basePath = process.env.NEXT_PUBLIC_BASE_PATH || '';

// Keep app.sh's production build separate from any running development server.
// Without an override, use a port-scoped directory for development instances.
const distDir = process.env.MEMORANEXUS_CONSOLE_DIST_DIR || (
  process.env.PORT && process.env.PORT !== '9999' ? `.next-${process.env.PORT}` : '.next'
);

// Maximum request body size (see src/lib/upload-limit.ts): Next.js truncates a longer body
// that passes through middleware (default 10MB), so the middleware refuses one with a 413.
const maxUploadBodySize = maxUploadBytes();

const nextConfig: NextConfig = {
  allowedDevOrigins: resolveAllowedDevOrigins(
    os.networkInterfaces(),
    os.hostname(),
    process.env.MEMORANEXUS_ALLOWED_DEV_ORIGINS
  ),
  output: 'standalone',
  distDir,
  basePath: basePath,
  assetPrefix: basePath,
  // Disable request logging in production
  logging: false,
  experimental: {
    proxyClientMaxBodySize: maxUploadBodySize,
  },
  // Set the monorepo root explicitly to avoid detecting wrong lockfiles in parent directories
  turbopack: {
    root: path.resolve(__dirname, '..'),
  },
};

export default withNextIntl(nextConfig);
