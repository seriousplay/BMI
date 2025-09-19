import React from 'react';
import { Typography } from 'antd';

const { Title } = Typography;

export const ToolDetail: React.FC = () => {
  return (
    <div className="p-6">
      <Title level={2}>工具详情</Title>
      <p>工具详情页面开发中...</p>
    </div>
  );
};

export default ToolDetail;