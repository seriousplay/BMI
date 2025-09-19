import React from 'react';
import { Result, Button } from 'antd';
import { Link } from 'react-router-dom';

export const UnauthorizedPage: React.FC = () => {
  return (
    <div className="min-h-screen flex items-center justify-center">
      <Result
        status="403"
        title="403"
        subTitle="抱歉，您没有权限访问此页面。"
        extra={
          <Link to="/dashboard">
            <Button type="primary">返回首页</Button>
          </Link>
        }
      />
    </div>
  );
};

export default UnauthorizedPage;