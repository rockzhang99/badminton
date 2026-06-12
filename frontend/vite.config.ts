import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

export default defineConfig({
  plugins: [uni()],
  css: {
    preprocessorOptions: {
      scss: {
        api: 'modern',
        // 同时注入项目设计变量 + uview-plus 完整主题变量（$u-content-color 等），
        // 否则 uview-plus 组件（如 u-loading-icon）的 SCSS 会因变量未定义而编译失败
        additionalData: [
          `@use "@/styles/variables.scss" as *;`,
          `$u-primary: $court;`,
          `$u-success: $court;`,
          `$u-warning: $signal;`,
          `$u-error: $signal;`,
          `@import "uview-plus/theme.scss";`,
          ``,
        ].join('\n'),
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
      '/admin': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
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
