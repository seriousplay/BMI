import React from 'react';
import { Spin } from 'antd';
import { LoadingOutlined } from '@ant-design/icons';

interface LoadingSpinnerProps {
  size?: 'small' | 'default' | 'large';
  tip?: string;
  spinning?: boolean;
  children?: React.ReactNode;
  className?: string;
  indicator?: React.ReactNode;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'default',
  tip,
  spinning = true,
  children,
  className,
  indicator,
}) => {
  const defaultIndicator = <LoadingOutlined style={{ fontSize: 24 }} spin />;

  if (children) {
    return (
      <Spin
        size={size}
        tip={tip}
        spinning={spinning}
        indicator={indicator || defaultIndicator}
        className={className}
      >
        {children}
      </Spin>
    );
  }

  return (
    <div className={`flex items-center justify-center ${className || ''}`}>
      <Spin
        size={size}
        tip={tip}
        spinning={spinning}
        indicator={indicator || defaultIndicator}
      />
    </div>
  );
};

export default LoadingSpinner;