import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import { initSentry } from './utils/errorHandler';
import * as Sentry from '@sentry/react';
import './index.css';

// 初始化Sentry错误监控
// TODO: 在.env文件中配置VITE_SENTRY_DSN
const sentryDsn = import.meta.env.VITE_SENTRY_DSN || '';
if (sentryDsn) {
  initSentry(sentryDsn);
} else {
  console.warn('Sentry DSN未配置，错误监控未启用。请在.env文件中设置VITE_SENTRY_DSN');
}

// 创建Error Boundary来捕获React组件错误
const SentryErrorBoundary = Sentry.withErrorBoundary(React.Fragment, {
  fallback: ({ error, resetError }) => (
    <div style={{ padding: '20px', textAlign: 'center' }}>
      <h2>出现了一些问题</h2>
      <p>抱歉，应用遇到了一个错误。我们的团队已经收到通知。</p>
      {process.env.NODE_ENV === 'development' && (
        <details style={{ marginTop: '20px' }}>
          <summary>错误详情（开发模式）</summary>
          <pre style={{ textAlign: 'left', marginTop: '10px', padding: '10px', background: '#f5f5f5' }}>
            {error?.toString()}
          </pre>
        </details>
      )}
      <button 
        onClick={() => resetError()}
        style={{ marginTop: '20px', padding: '10px 20px', cursor: 'pointer' }}
      >
        刷新页面
      </button>
    </div>
  ),
});

const rootElement = document.getElementById('root');
if (!rootElement) {
  throw new Error("Could not find root element to mount to");
}

const root = ReactDOM.createRoot(rootElement);
root.render(
  <React.StrictMode>
    <SentryErrorBoundary>
      <App />
    </SentryErrorBoundary>
  </React.StrictMode>
);
