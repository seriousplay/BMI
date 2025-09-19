/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_APP_NAME: string
  readonly VITE_APP_SHORT_NAME: string
  readonly VITE_APP_DESCRIPTION: string
  readonly VITE_NODE_ENV: string
  readonly VITE_GOOGLE_CLIENT_ID: string
  readonly VITE_MICROSOFT_CLIENT_ID: string
  readonly VITE_ENABLE_AI_TUTOR: string
  readonly VITE_ENABLE_VOICE_INPUT: string
  readonly VITE_ENABLE_SOCIAL_LOGIN: string
  readonly VITE_GOOGLE_ANALYTICS_ID: string
  readonly VITE_MIXPANEL_TOKEN: string
  readonly VITE_DEBUG: string
  readonly VITE_LOG_LEVEL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

// Global notification function
declare global {
  interface Window {
    showNotification: (notification: {
      type: 'info' | 'success' | 'warning' | 'error'
      title: string
      message: string
      action?: {
        label: string
        url: string
      }
    }) => void
  }
}