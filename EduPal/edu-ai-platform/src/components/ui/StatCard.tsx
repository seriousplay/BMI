import React from 'react';
import { Card, Statistic, Space, Button, Tooltip, Progress } from 'antd';
import { 
  ArrowUpOutlined, 
  ArrowDownOutlined, 
  InfoCircleOutlined,
  MoreOutlined 
} from '@ant-design/icons';

interface StatCardProps {
  title: string;
  value: string | number;
  prefix?: React.ReactNode;
  suffix?: React.ReactNode;
  precision?: number;
  formatter?: (value: string | number | undefined) => React.ReactNode;
  
  // 趋势指标
  trend?: {
    value: number;
    label?: string;
    type?: 'increase' | 'decrease';
  };
  
  // 进度条
  progress?: {
    percent: number;
    strokeColor?: string;
    status?: 'normal' | 'exception' | 'active' | 'success';
  };
  
  // 样式
  icon?: React.ReactNode;
  color?: string;
  loading?: boolean;
  bordered?: boolean;
  
  // 交互
  clickable?: boolean;
  onClick?: () => void;
  actions?: Array<{
    key: string;
    label: string;
    icon?: React.ReactNode;
    onClick: () => void;
  }>;
  
  // 提示信息
  tooltip?: string;
  description?: string;
  
  // 布局
  size?: 'small' | 'default' | 'large';
  className?: string;
  style?: React.CSSProperties;
}

const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  prefix,
  suffix,
  precision,
  formatter,
  trend,
  progress,
  icon,
  color = '#1890ff',
  loading = false,
  bordered = true,
  clickable = false,
  onClick,
  actions = [],
  tooltip,
  description,
  size = 'default',
  className,
  style,
}) => {
  // 获取卡片大小对应的样式
  const getSizeStyles = () => {
    switch (size) {
      case 'small':
        return {
          padding: '16px',
          minHeight: '120px',
        };
      case 'large':
        return {
          padding: '32px',
          minHeight: '200px',
        };
      default:
        return {
          padding: '24px',
          minHeight: '160px',
        };
    }
  };

  // 获取趋势图标和颜色
  const getTrendIndicator = () => {
    if (!trend) return null;

    const isIncrease = trend.type === 'increase' || trend.value > 0;
    const trendColor = isIncrease ? '#52c41a' : '#ff4d4f';
    const TrendIcon = isIncrease ? ArrowUpOutlined : ArrowDownOutlined;

    return (
      <span style={{ color: trendColor }} className="text-sm">
        <TrendIcon /> {Math.abs(trend.value)}%
        {trend.label && <span className="ml-1">{trend.label}</span>}
      </span>
    );
  };

  const sizeStyles = getSizeStyles();

  return (
    <Card
      loading={loading}
      bordered={bordered}
      hoverable={clickable}
      className={`${clickable ? 'cursor-pointer' : ''} ${className || ''}`}
      style={{ ...style }}
      bodyStyle={sizeStyles}
      onClick={clickable ? onClick : undefined}
      extra={
        actions.length > 0 ? (
          <Button
            type="text"
            size="small"
            icon={<MoreOutlined />}
            onClick={(e) => {
              e.stopPropagation();
              // 这里可以显示下拉菜单
            }}
          />
        ) : null
      }
    >
      <div className="flex items-start justify-between h-full">
        <div className="flex-1">
          {/* 标题和提示 */}
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-gray-600 text-sm font-medium">{title}</span>
            {tooltip && (
              <Tooltip title={tooltip}>
                <InfoCircleOutlined className="text-gray-400 text-xs" />
              </Tooltip>
            )}
          </div>

          {/* 主要数值 */}
          <div className="mb-2">
            <Statistic
              value={value}
              prefix={prefix}
              suffix={suffix}
              precision={precision}
              formatter={formatter}
              valueStyle={{
                fontSize: size === 'large' ? '32px' : size === 'small' ? '20px' : '24px',
                fontWeight: 'bold',
                color: color,
              }}
            />
          </div>

          {/* 描述文字 */}
          {description && (
            <div className="text-gray-500 text-xs mb-2">
              {description}
            </div>
          )}

          {/* 趋势和进度条 */}
          <div className="space-y-2">
            {trend && (
              <div className="flex items-center justify-between">
                {getTrendIndicator()}
              </div>
            )}
            
            {progress && (
              <Progress
                percent={progress.percent}
                strokeColor={progress.strokeColor || color}
                status={progress.status}
                size="small"
                showInfo={false}
              />
            )}
          </div>
        </div>

        {/* 图标 */}
        {icon && (
          <div 
            className="flex items-center justify-center w-12 h-12 rounded-full bg-opacity-10"
            style={{ backgroundColor: color }}
          >
            <span style={{ color, fontSize: '24px' }}>
              {icon}
            </span>
          </div>
        )}
      </div>
    </Card>
  );
};

export default StatCard;