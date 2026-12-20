import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// React calls /api/... and Vite forwards it to Express (API_TARGET in Docker, port 4000 locally).
const target = process.env.API_TARGET || 'http://localhost:4000';
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, host: true, proxy: { '/api': target } },
  preview: { port: 5173, host: true, proxy: { '/api': target } },
  test: { environment: 'jsdom', globals: true, setupFiles: './src/setupTests.js' },
});
