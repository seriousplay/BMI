import path from 'path';
import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, '.', '');
    return {
      server: {
        port: 3000,
        host: '0.0.0.0',
      },
      plugins: [react()],
      build: {
        chunkSizeWarningLimit: 1000,
        rollupOptions: {
          output: {
            manualChunks: (id) => {
              // React核心库
              if (id.includes('node_modules/react') || id.includes('node_modules/react-dom')) {
                return 'react-vendor';
              }
              // UI图标库
              if (id.includes('node_modules/lucide-react')) {
                return 'ui-vendor';
              }
              // PDF导出 - 懒加载
              if (id.includes('node_modules/html2canvas') || id.includes('node_modules/jspdf')) {
                return 'pdf-vendor';
              }
              // 图表库 - 懒加载
              if (id.includes('node_modules/recharts')) {
                return 'chart-vendor';
              }
              // Supabase
              if (id.includes('node_modules/@supabase')) {
                return 'supabase-vendor';
              }
              // AI服务
              if (id.includes('node_modules/@google/genai')) {
                return 'gemini-vendor';
              }
              // 工具库
              if (id.includes('node_modules/lunar-javascript')) {
                return 'utils-vendor';
              }
              // 其他node_modules统一打包
              if (id.includes('node_modules')) {
                return 'vendor';
              }
            }
          }
        },
        // 压缩优化
        minify: 'terser',
        terserOptions: {
          compress: {
            drop_console: mode === 'production',
            drop_debugger: mode === 'production'
          }
        },
        // CSS代码分割
        cssCodeSplit: true,
        // 源码映射（开发时启用，生产时禁用）
        sourcemap: mode !== 'production'
      },
      define: {
        'process.env.API_KEY': JSON.stringify(env.GEMINI_API_KEY),
        'process.env.GEMINI_API_KEY': JSON.stringify(env.GEMINI_API_KEY),
        'process.env.AI_PROVIDER': JSON.stringify(env.AI_PROVIDER || 'tongyi'),
        'process.env.TONGYI_API_KEY': JSON.stringify(env.TONGYI_API_KEY),
        'process.env.ZHIPU_API_KEY': JSON.stringify(env.ZHIPU_API_KEY),
        'process.env.DEEPSEEK_API_KEY': JSON.stringify(env.DEEPSEEK_API_KEY),
        'process.env.TONGYI_MODEL': JSON.stringify(env.TONGYI_MODEL || 'qwen-turbo'),
        'process.env.ZHIPU_MODEL': JSON.stringify(env.ZHIPU_MODEL || 'glm-4'),
        'process.env.DEEPSEEK_MODEL': JSON.stringify(env.DEEPSEEK_MODEL || 'deepseek-chat'),
        'import.meta.env.VITE_TONGYI_API_KEY': JSON.stringify(env.TONGYI_API_KEY),
        'import.meta.env.VITE_ZHIPU_API_KEY': JSON.stringify(env.ZHIPU_API_KEY),
        'import.meta.env.VITE_DEEPSEEK_API_KEY': JSON.stringify(env.DEEPSEEK_API_KEY),
        'import.meta.env.VITE_TONGYI_MODEL': JSON.stringify(env.TONGYI_MODEL || 'qwen-turbo'),
        'import.meta.env.VITE_ZHIPU_MODEL': JSON.stringify(env.ZHIPU_MODEL || 'glm-4'),
        'import.meta.env.VITE_DEEPSEEK_MODEL': JSON.stringify(env.DEEPSEEK_MODEL || 'deepseek-chat')
      },
      resolve: {
        alias: {
          '@': path.resolve(__dirname, '.'),
        }
      }
    };
});
