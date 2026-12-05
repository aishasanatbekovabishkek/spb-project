import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],

  server: {
    port: 5173,

    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },

  test: {
    environment: 'jsdom',
    restoreMocks: true,
    clearMocks: true,
    
    // Добавляем настройки для отчета о покрытии
    coverage: {
      provider: 'v8',
      reporter: ['text', 'lcov', 'html'],
      reportsDirectory: './coverage',
      exclude: [
        'node_modules/',
        'src/test/',
        '*/.config.*',
        '*/.d.ts',
        'src/main.tsx'
      ]
    }
  },
})