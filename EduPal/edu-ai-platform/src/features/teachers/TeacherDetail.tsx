import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const TeacherDetail: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>教师详情</Title>
      <p>教师详情页面开发中...</p>
    </div>
  );
};

export default TeacherDetail;