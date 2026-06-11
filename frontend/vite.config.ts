import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

export default defineConfig({
  plugins: [uni()],
  css: {
    preprocessorOptions: {
      scss: {
        api: 'modern',
        additionalData: `@use "@/styles/variables.scss" as *;\n`,
      },
    },
  },
  resolve: {
    alias: {
      '@': '/src',
    },
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/wx': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/common': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
