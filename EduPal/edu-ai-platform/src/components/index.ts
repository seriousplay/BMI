// 组件库总导出文件

// UI基础组件
export * from './ui';

// 表单组件
export { default as DynamicForm } from './forms/DynamicForm';
export type { FormField, FormConfig } from './forms/DynamicForm';

// 编辑器组件
export { default as ResultEditor } from './editor/ResultEditor';
export type { ResultData, EditorMode, ContentFormat } from './editor/ResultEditor';

// 布局组件 (通过app导出)
export { default as MainLayout } from '../app/layout/MainLayout';
export { default as AuthLayout } from '../app/layout/AuthLayout';