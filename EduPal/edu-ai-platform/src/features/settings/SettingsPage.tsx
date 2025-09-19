import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const SettingsPage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>系统设置</Title>
      <p>设置页面开发中...</p>
    </div>
  );
};

export default SettingsPage;