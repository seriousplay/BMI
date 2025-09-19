import React from 'react';
import { Empty, Button } from 'antd';
import { PlusOutlined, ReloadOutlined } from '@ant-design/icons';

interface EmptyStateProps {
  title?: string;
  description?: string;
  image?: React.ReactNode | string;
  imageStyle?: React.CSSProperties;
  children?: React.ReactNode;
  showCreateButton?: boolean;
  showRefreshButton?: boolean;
  createButtonText?: string;
  refreshButtonText?: string;
  onCreateClick?: () => void;
  onRefreshClick?: () => void;
  className?: string;
}

const EmptyState: React.FC<EmptyStateProps> = ({
  title = '暂无数据',
  description = '当前没有可显示的内容',
  image,
  imageStyle,
  children,
  showCreateButton = false,
  showRefreshButton = false,
  createButtonText = '创建',
  refreshButtonText = '刷新',
  onCreateClick,
  onRefreshClick,
  className,
}) => {
  return (
    <div className={`flex items-center justify-center min-h-[300px] ${className || ''}`}>
      <Empty
        image={image}
        imageStyle={{ height: 60, ...imageStyle }}
        description={
          <div className="text-center">
            <div className="text-lg font-medium text-gray-900 mb-2">{title}</div>
            <div className="text-gray-500">{description}</div>
          </div>
        }
      >
        {children || (
          <div className="space-x-3 mt-4">
            {showCreateButton && onCreateClick && (
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={onCreateClick}
              >
                {createButtonText}
              </Button>
            )}
            {showRefreshButton && onRefreshClick && (
              <Button
                icon={<ReloadOutlined />}
                onClick={onRefreshClick}
              >
                {refreshButtonText}
              </Button>
            )}
          </div>
        )}
      </Empty>
    </div>
  );
};

export default EmptyState;