import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const AnalyticsPage: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>数据分析</Title>
      <p>数据分析页面开发中...</p>
    </div>
  );
};

export default AnalyticsPage;