import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const StudentsPage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>学生管理</Title>
      <p>学生管理页面开发中...</p>
    </div>
  );
};

export default StudentsPage;