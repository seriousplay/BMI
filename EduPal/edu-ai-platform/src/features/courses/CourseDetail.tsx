import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const CourseDetail: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>课程详情</Title>
      <p>课程详情页面开发中...</p>
    </div>
  );
};

export default CourseDetail;