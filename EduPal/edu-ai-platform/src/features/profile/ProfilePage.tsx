import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const ProfilePage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>个人资料</Title>
      <p>个人资料页面开发中...</p>
    </div>
  );
};

export default ProfilePage;