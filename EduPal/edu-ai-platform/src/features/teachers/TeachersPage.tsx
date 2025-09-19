import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const TeachersPage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>教师管理</Title>
      <p>教师管理页面开发中...</p>
    </div>
  );
};

export default TeachersPage;