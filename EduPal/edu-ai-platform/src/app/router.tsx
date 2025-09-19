import React, { lazy, Suspense, useEffect } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Spin, Result } from 'antd';
import MainLayout from './layout/MainLayout';
import AuthLayout from './layout/AuthLayout';
import { useAuthStore } from './store/authStore';
import { useUIStore } from './store/uiStore';

// 懒加载组件 - 主要功能页面
const Dashboard = lazy(() => import('../features/dashboard/Dashboard'));
const ToolsPage = lazy(() => import('../features/tools/ToolsPage'));
const ToolDetail = lazy(() => import('../features/tools/ToolDetail'));
const AnalyticsPage = lazy(() => import('../features/analytics/AnalyticsPage'));
const SettingsPage = lazy(() => import('../features/settings/SettingsPage'));
const ProfilePage = lazy(() => import('../features/profile/ProfilePage'));

// 认证页面
const LoginPage = lazy(() => import('../features/auth').then(module => ({ default: module.LoginPage })));
const RegisterPage = lazy(() => import('../features/auth').then(module => ({ default: module.RegisterPage })));
const ForgotPasswordPage = lazy(() => import('../features/auth').then(module => ({ default: module.ForgotPasswordPage })));

// 课程相关页面 (根据角色显示)
const CoursesPage = lazy(() => import('../features/courses/CoursesPage'));
const CourseDetail = lazy(() => import('../features/courses/CourseDetail'));

// 学生专属页面
const StudentsPage = lazy(() => import('../features/students/StudentsPage'));
const StudentDetail = lazy(() => import('../features/students/StudentDetail'));

// 教师专属页面
const TeachersPage = lazy(() => import('../features/teachers/TeachersPage'));
const TeacherDetail = lazy(() => import('../features/teachers/TeacherDetail'));

// 错误页面
const NotFoundPage = lazy(() => import('../features/error/NotFoundPage'));
const UnauthorizedPage = lazy(() => import('../features/error/UnauthorizedPage'));

// 加载中组件
const LoadingFallback: React.FC = () => (
  <div className="min-h-[300px] flex items-center justify-center">
    <Spin size="large" tip="页面加载中..." />
  </div>
);

// 受保护的路由组件
const ProtectedRoute: React.FC<{ children: React.ReactNode; requiredRole?: string }> = ({ 
  children, 
  requiredRole 
}) => {
  const { user, isAuthenticated } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/auth/login" replace />;
  }

  if (requiredRole && user?.role !== requiredRole && user?.role !== 'admin') {
    return <Navigate to="/unauthorized" replace />;
  }

  return <>{children}</>;
};

// 公共路由组件（只有未登录用户可以访问）
const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuthStore();

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
};

const AppRouter: React.FC = () => {
  return (
    <Suspense fallback={<LoadingFallback />}>
      <Routes>
        {/* 认证相关路由 */}
        <Route path="/auth/login" element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        } />
        <Route path="/auth/register" element={
          <PublicRoute>
            <RegisterPage />
          </PublicRoute>
        } />
        <Route path="/auth/forgot-password" element={
          <PublicRoute>
            <ForgotPasswordPage />
          </PublicRoute>
        } />
        <Route path="/auth/*" element={<Navigate to="/auth/login" replace />} />

        {/* 主应用路由 */}
        <Route
          path="/*"
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          {/* 仪表板 */}
          <Route path="dashboard" element={<Dashboard />} />
          
          {/* 工具相关 */}
          <Route path="tools" element={<ToolsPage />} />
          <Route path="tools/:toolId" element={<ToolDetail />} />
          
          {/* 数据分析 */}
          <Route path="analytics" element={<AnalyticsPage />} />
          
          {/* 设置页面 */}
          <Route path="settings" element={<SettingsPage />} />
          
          {/* 个人资料 */}
          <Route path="profile" element={<ProfilePage />} />
          
          {/* 默认重定向到仪表板 */}
          <Route index element={<Navigate to="/dashboard" replace />} />
        </Route>

        {/* 错误页面 */}
        <Route path="/unauthorized" element={<UnauthorizedPage />} />
        <Route path="/404" element={<NotFoundPage />} />
        
        {/* 根路径重定向 */}
        <Route path="/" element={<Navigate to="/auth/login" replace />} />
        
        {/* 捕获所有未匹配的路由 */}
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </Suspense>
  );
};

export default AppRouter;