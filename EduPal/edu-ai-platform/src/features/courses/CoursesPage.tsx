import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const CoursesPage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>课程管理</Title>
      <p>课程管理页面开发中...</p>
    </div>
  );
};

export default CoursesPage;