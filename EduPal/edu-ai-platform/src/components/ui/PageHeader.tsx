import React from 'react';
import { PageHeader as AntPageHeader, Breadcrumb, Space, Button, Tag } from 'antd';
import { ArrowLeftOutlined, HomeOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

interface BreadcrumbItem {
  title: string;
  path?: string;
  icon?: React.ReactNode;
}

interface PageHeaderProps {
  title: string;
  subTitle?: string;
  breadcrumbs?: BreadcrumbItem[];
  showBack?: boolean;
  backText?: string;
  onBack?: () => void;
  tags?: Array<{
    text: string;
    color?: string;
  }>;
  extra?: React.ReactNode;
  actions?: Array<{
    key: string;
    label: string;
    icon?: React.ReactNode;
    type?: 'default' | 'primary' | 'dashed' | 'link' | 'text';
    danger?: boolean;
    onClick: () => void;
  }>;
  className?: string;
  children?: React.ReactNode;
}

const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  subTitle,
  breadcrumbs,
  showBack = false,
  backText = '返回',
  onBack,
  tags,
  extra,
  actions,
  className,
  children,
}) => {
  const navigate = useNavigate();

  const handleBack = () => {
    if (onBack) {
      onBack();
    } else {
      navigate(-1);
    }
  };

  const breadcrumbItems = breadcrumbs?.map((item, index) => ({
    title: (
      <span className="flex items-center space-x-1">
        {item.icon}
        <span>{item.title}</span>
      </span>
    ),
    href: item.path,
  }));

  return (
    <div className={`bg-white border-b border-gray-200 ${className || ''}`}>
      {/* 面包屑 */}
      {breadcrumbs && breadcrumbs.length > 0 && (
        <div className="px-6 pt-4">
          <Breadcrumb
            items={[
              {
                title: (
                  <span className="flex items-center space-x-1">
                    <HomeOutlined />
                    <span>首页</span>
                  </span>
                ),
                href: '/dashboard',
              },
              ...breadcrumbItems!,
            ]}
          />
        </div>
      )}

      {/* 页面头部 */}
      <div className="px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {/* 返回按钮 */}
            {showBack && (
              <Button
                type="text"
                icon={<ArrowLeftOutlined />}
                onClick={handleBack}
                className="flex items-center"
              >
                {backText}
              </Button>
            )}

            {/* 标题和副标题 */}
            <div>
              <div className="flex items-center space-x-3">
                <h1 className="text-2xl font-bold text-gray-900">{title}</h1>
                {tags && (
                  <Space>
                    {tags.map((tag, index) => (
                      <Tag key={index} color={tag.color}>
                        {tag.text}
                      </Tag>
                    ))}
                  </Space>
                )}
              </div>
              {subTitle && (
                <p className="mt-1 text-gray-600">{subTitle}</p>
              )}
            </div>
          </div>

          {/* 右侧操作 */}
          <div className="flex items-center space-x-3">
            {actions && (
              <Space>
                {actions.map((action) => (
                  <Button
                    key={action.key}
                    type={action.type || 'default'}
                    icon={action.icon}
                    danger={action.danger}
                    onClick={action.onClick}
                  >
                    {action.label}
                  </Button>
                ))}
              </Space>
            )}
            {extra}
          </div>
        </div>

        {/* 额外内容 */}
        {children && (
          <div className="mt-4">
            {children}
          </div>
        )}
      </div>
    </div>
  );
};

export default PageHeader;