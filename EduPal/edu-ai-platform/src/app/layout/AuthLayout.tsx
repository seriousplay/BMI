import React from 'react';
import { Outlet } from 'react-router-dom';
import { Layout, Card, Switch, Tooltip, theme } from 'antd';
import { SunOutlined, MoonOutlined, GlobalOutlined } from '@ant-design/icons';
import { useUIStore } from '../store/uiStore';

const { Content } = Layout;
const { useToken } = theme;

const AuthLayout: React.FC = () => {
  const { token } = useToken();
  const { 
    theme: currentTheme, 
    language, 
    setTheme, 
    setLanguage 
  } = useUIStore();

  return (
    <Layout className="min-h-screen">
      {/* 背景和装饰 */}
      <div className="fixed inset-0 bg-gradient-to-br from-blue-50 via-white to-purple-50">
        {/* 装饰性几何图形 */}
        <div className="absolute top-0 left-0 w-96 h-96 bg-blue-100 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob"></div>
        <div className="absolute top-0 right-0 w-96 h-96 bg-purple-100 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-2000"></div>
        <div className="absolute -bottom-8 left-20 w-96 h-96 bg-pink-100 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-4000"></div>
      </div>

      <Content className="relative z-10 flex items-center justify-center p-6">
        <div className="w-full max-w-md">
          {/* Logo 和标题 */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl mb-4 shadow-lg">
              <span className="text-white font-bold text-2xl">E</span>
            </div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">EduAI 平台</h1>
            <p className="text-gray-600">让AI赋能教育，让学习更高效</p>
          </div>

          {/* 主要内容卡片 */}
          <Card
            className="shadow-xl border-0 backdrop-blur-sm"
            style={{
              background: 'rgba(255, 255, 255, 0.95)',
              borderRadius: token.borderRadiusLG,
            }}
            bodyStyle={{ 
              padding: '32px',
            }}
          >
            <Outlet />
          </Card>

          {/* 底部链接 */}
          <div className="text-center mt-8 space-y-4">
            <div className="flex justify-center space-x-6 text-sm">
              <a 
                href="#" 
                className="text-gray-500 hover:text-blue-500 transition-colors"
              >
                使用条款
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-blue-500 transition-colors"
              >
                隐私政策
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-blue-500 transition-colors"
              >
                帮助支持
              </a>
            </div>
            
            <div className="text-xs text-gray-400">
              © 2024 EduAI 平台. 保留所有权利.
            </div>
          </div>
        </div>
      </Content>

      {/* 右上角设置 */}
      <div className="fixed top-6 right-6 z-20 flex items-center space-x-3">
        {/* 语言切换 */}
        <Tooltip title="语言设置">
          <div className="bg-white bg-opacity-90 backdrop-blur-sm rounded-full p-2 shadow-lg hover:shadow-xl transition-all">
            <GlobalOutlined 
              className="text-gray-600 hover:text-blue-500 cursor-pointer text-lg"
              onClick={() => setLanguage(language === 'zh-CN' ? 'en-US' : 'zh-CN')}
            />
          </div>
        </Tooltip>

        {/* 主题切换 */}
        <Tooltip title={currentTheme === 'light' ? '切换到深色模式' : '切换到浅色模式'}>
          <div className="bg-white bg-opacity-90 backdrop-blur-sm rounded-full p-1 shadow-lg hover:shadow-xl transition-all">
            <Switch
              size="small"
              checked={currentTheme === 'dark'}
              onChange={(checked) => setTheme(checked ? 'dark' : 'light')}
              checkedChildren={<MoonOutlined style={{ fontSize: '12px' }} />}
              unCheckedChildren={<SunOutlined style={{ fontSize: '12px' }} />}
            />
          </div>
        </Tooltip>
      </div>

      {/* 版本信息 */}
      <div className="fixed bottom-6 left-6 z-20">
        <div className="bg-white bg-opacity-70 backdrop-blur-sm rounded-lg px-3 py-1 shadow-sm">
          <span className="text-xs text-gray-500">v1.0.0</span>
        </div>
      </div>
    </Layout>
  );
};

export default AuthLayout;