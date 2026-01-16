/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_TONGYI_API_KEY?: string;
  readonly VITE_ZHIPU_API_KEY?: string;
  readonly VITE_DEEPSEEK_API_KEY?: string;
  readonly VITE_TONGYI_MODEL?: string;
  readonly VITE_ZHIPU_MODEL?: string;
  readonly VITE_DEEPSEEK_MODEL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
