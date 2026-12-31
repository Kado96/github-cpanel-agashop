/// <reference types="vitest" />

import vue from '@vitejs/plugin-vue'
import path from 'path'
import { defineConfig } from 'vite'

// https://vitejs.dev/config/
export default defineConfig({
  base: './',
  plugins: [
    vue()
  ],
  build: {
    target: 'modules',
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
      },
      // Le build de production doit privilégier la taille et le temps de
      // téléchargement. Le code source reste lisible en développement.
      mangle: true,
      format: {
        comments: false,
      }
    },
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) return undefined;

          if (id.includes('/xlsx/')) return 'xlsx';
          if (id.includes('/@ionic/pwa-elements/')) return 'pwa-elements';
          if (id.includes('/@ionic/core/')) return 'ionic-core';
          if (id.includes('/@ionic/vue/')) return 'ionic-vue';
          if (id.includes('/ionicons/')) return 'ionicons';
          if (id.includes('/@stencil/')) return 'ionic-core';
          if (id.includes('/vue/') || id.includes('/vue-router/') || id.includes('/vuex/')) {
            return 'vue';
          }
          if (id.includes('/axios/')) return 'http';

          return 'vendor';
        }
      }
    }
  },
  esbuild: {
    drop: process.env.NODE_ENV === 'production' ? ['console', 'debugger'] : [],
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  test: {
    globals: true,
    environment: 'jsdom'
  }
})
