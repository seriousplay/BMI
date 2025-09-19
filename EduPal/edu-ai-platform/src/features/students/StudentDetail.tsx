import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const StudentDetail: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>学生详情</Title>
      <p>学生详情页面开发中...</p>
    </div>
  );
};

export default StudentDetail;