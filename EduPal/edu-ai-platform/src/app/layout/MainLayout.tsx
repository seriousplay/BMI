import React, { useEffect } from 'react';
import { Outlet, useLocation, useNavigate } from 'react-router-dom';
import { 
  Layout, 
  Menu, 
  Button, 
  Dropdown, 
  Badge, 
  Avatar, 
  Space, 
  Breadcrumb,
  Tooltip,
  Switch,
  theme
} from 'antd';
import {
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  DashboardOutlined,
  ToolOutlined,
  BarChartOutlined,
  SettingOutlined,
  UserOutlined,
  BellOutlined,
  LogoutOutlined,
  MoonOutlined,
  SunOutlined,
  HomeOutlined,
} from '@ant-design/icons';

import { useAuthStore } from '../store/authStore';
import { useUIStore } from '../store/uiStore';

const { Header, Sider, Content, Footer } = Layout;
const { useToken } = theme;

// 侧边栏菜单配置
const menuItems = [
  {
    key: '/dashboard',
    icon: <DashboardOutlined />,
    label: '仪表板',
  },
  {
    key: '/tools',
    icon: <ToolOutlined />,
    label: 'AI工具',
    children: [
      {
        key: '/tools',
        label: '工具列表',
      },
      {
        key: '/tools/favorites',
        label: '我的收藏',
      },
      {
        key: '/tools/history',
        label: '使用记录',
      },
    ],
  },
  {
    key: '/analytics',
    icon: <BarChartOutlined />,
    label: '数据分析',
  },
  {
    key: '/settings',
    icon: <SettingOutlined />,
    label: '系统设置',
    children: [
      {
        key: '/settings/profile',
        label: '个人资料',
      },
      {
        key: '/settings/account',
        label: '账户设置',
      },
      {
        key: '/settings/notifications',
        label: '通知设置',
      },
    ],
  },
];

const MainLayout: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { token } = useToken();
  
  const { user, logout } = useAuthStore();
  const {
    theme: currentTheme,
    sidebarCollapsed,
    pageTitle,
    breadcrumbs,
    notifications,
    unreadCount,
    setTheme,
    toggleSidebar,
    setBreadcrumbs,
    setPageTitle,
    updateScreenSize,
  } = useUIStore();

  // 监听路由变化，更新面包屑和页面标题
  useEffect(() => {
    const path = location.pathname;
    const pathSegments = path.split('/').filter(Boolean);
    
    // 生成面包屑
    const breadcrumbItems = [
      { title: '首页', path: '/dashboard', icon: 'HomeOutlined' }
    ];

    // 根据路径生成面包屑
    if (pathSegments.length > 0) {
      const routeMap: Record<string, string> = {
        'dashboard': '仪表板',
        'tools': 'AI工具',
        'analytics': '数据分析',
        'settings': '系统设置',
        'profile': '个人资料',
      };

      pathSegments.forEach((segment, index) => {
        const currentPath = '/' + pathSegments.slice(0, index + 1).join('/');
        const title = routeMap[segment] || segment;
        breadcrumbItems.push({ title, path: currentPath });
      });
    }

    setBreadcrumbs(breadcrumbItems.slice(1)); // 移除首页，因为它已经在侧边栏中了
    
    // 设置页面标题
    const lastItem = breadcrumbItems[breadcrumbItems.length - 1];
    setPageTitle(lastItem.title);
  }, [location.pathname, setBreadcrumbs, setPageTitle]);

  // 初始化时更新屏幕尺寸
  useEffect(() => {
    updateScreenSize();
  }, [updateScreenSize]);

  // 用户下拉菜单
  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
      onClick: () => navigate('/settings/profile'),
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: '账户设置',
      onClick: () => navigate('/settings/account'),
    },
    {
      type: 'divider',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: logout,
    },
  ];

  // 通知下拉菜单
  const notificationMenuItems = notifications.slice(0, 5).map(notification => ({
    key: notification.id,
    label: (
      <div className="max-w-xs">
        <div className="font-medium text-gray-900">{notification.title}</div>
        <div className="text-sm text-gray-500 mt-1 truncate">{notification.message}</div>
        <div className="text-xs text-gray-400 mt-1">
          {new Date(notification.createdAt).toLocaleString()}
        </div>
      </div>
    ),
  }));

  if (notificationMenuItems.length === 0) {
    notificationMenuItems.push({
      key: 'empty',
      label: <div className="text-gray-500 text-center py-4">暂无通知</div>,
    });
  } else {
    notificationMenuItems.push({
      type: 'divider',
      key: 'divider',
    } as any);
    notificationMenuItems.push({
      key: 'view-all',
      label: <div className="text-center text-blue-500 hover:text-blue-700">查看全部通知</div>,
      onClick: () => navigate('/notifications'),
    });
  }

  return (
    <Layout className="min-h-screen">
      {/* 侧边栏 */}
      <Sider
        trigger={null}
        collapsible
        collapsed={sidebarCollapsed}
        width={240}
        style={{
          background: token.colorBgContainer,
        }}
        className="border-r border-gray-200"
      >
        {/* Logo */}
        <div className="h-16 flex items-center justify-center border-b border-gray-200">
          {!sidebarCollapsed ? (
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold">E</span>
              </div>
              <span className="font-bold text-lg">EduAI</span>
            </div>
          ) : (
            <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold">E</span>
            </div>
          )}
        </div>

        {/* 菜单 */}
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          defaultOpenKeys={['/tools', '/settings']}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{
            borderRight: 'none',
            background: 'transparent',
          }}
        />
      </Sider>

      <Layout>
        {/* 顶部导航栏 */}
        <Header
          style={{
            background: token.colorBgContainer,
            padding: '0 24px',
            borderBottom: '1px solid #f0f0f0',
          }}
          className="flex items-center justify-between"
        >
          <div className="flex items-center space-x-4">
            {/* 折叠按钮 */}
            <Button
              type="text"
              icon={sidebarCollapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={toggleSidebar}
              style={{
                fontSize: '16px',
                width: 40,
                height: 40,
              }}
            />

            {/* 面包屑 */}
            {breadcrumbs.length > 0 && (
              <Breadcrumb
                items={[
                  {
                    title: <HomeOutlined />,
                    href: '/dashboard',
                  },
                  ...breadcrumbs.map(item => ({
                    title: item.title,
                    href: item.path,
                  }))
                ]}
              />
            )}
          </div>

          <div className="flex items-center space-x-4">
            {/* 主题切换 */}
            <Tooltip title={currentTheme === 'light' ? '切换到深色模式' : '切换到浅色模式'}>
              <Switch
                checked={currentTheme === 'dark'}
                onChange={(checked) => setTheme(checked ? 'dark' : 'light')}
                checkedChildren={<MoonOutlined />}
                unCheckedChildren={<SunOutlined />}
              />
            </Tooltip>

            {/* 通知 */}
            <Dropdown
              menu={{ items: notificationMenuItems }}
              trigger={['click']}
              placement="bottomRight"
            >
              <Button type="text" className="flex items-center">
                <Badge count={unreadCount} size="small">
                  <BellOutlined style={{ fontSize: '16px' }} />
                </Badge>
              </Button>
            </Dropdown>

            {/* 用户菜单 */}
            <Dropdown
              menu={{ items: userMenuItems }}
              trigger={['click']}
              placement="bottomRight"
            >
              <div className="flex items-center space-x-2 cursor-pointer hover:bg-gray-50 px-2 py-1 rounded">
                <Avatar
                  size="small"
                  src={user?.avatar}
                  icon={<UserOutlined />}
                />
                <span className="hidden md:inline">{user?.username}</span>
              </div>
            </Dropdown>
          </div>
        </Header>

        {/* 主内容区域 */}
        <Content
          style={{
            margin: '24px 24px 0',
            padding: '24px',
            background: token.colorBgContainer,
            borderRadius: token.borderRadiusLG,
            minHeight: 'calc(100vh - 112px)',
          }}
        >
          <Outlet />
        </Content>

        {/* 页脚 */}
        <Footer style={{ textAlign: 'center', padding: '12px 50px' }}>
          <div className="text-gray-500 text-sm">
            EduAI 平台 ©2024 - 让AI赋能教育，让学习更高效
          </div>
        </Footer>
      </Layout>
    </Layout>
  );
};

export default MainLayout;