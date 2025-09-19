import React from 'react';
import { Modal, Button, Space } from 'antd';
import { 
  ExclamationCircleOutlined, 
  InfoCircleOutlined, 
  CheckCircleOutlined, 
  CloseCircleOutlined 
} from '@ant-design/icons';

interface ConfirmDialogProps {
  visible: boolean;
  title?: string;
  content?: React.ReactNode;
  type?: 'info' | 'success' | 'warning' | 'error';
  okText?: string;
  cancelText?: string;
  okType?: 'default' | 'primary' | 'dashed' | 'link' | 'text';
  cancelType?: 'default' | 'primary' | 'dashed' | 'link' | 'text';
  okButtonProps?: any;
  cancelButtonProps?: any;
  showCancel?: boolean;
  loading?: boolean;
  onOk?: () => void | Promise<void>;
  onCancel?: () => void;
  maskClosable?: boolean;
  width?: number;
  centered?: boolean;
  zIndex?: number;
  className?: string;
  autoFocusButton?: 'ok' | 'cancel' | null;
}

const ConfirmDialog: React.FC<ConfirmDialogProps> = ({
  visible,
  title,
  content,
  type = 'warning',
  okText = '确定',
  cancelText = '取消',
  okType = 'primary',
  cancelType = 'default',
  okButtonProps,
  cancelButtonProps,
  showCancel = true,
  loading = false,
  onOk,
  onCancel,
  maskClosable = false,
  width = 416,
  centered = true,
  zIndex = 1000,
  className,
  autoFocusButton = 'ok',
}) => {
  // 根据类型选择图标
  const getIcon = () => {
    const iconProps = { 
      style: { fontSize: '24px', marginRight: '12px' }
    };
    
    switch (type) {
      case 'info':
        return <InfoCircleOutlined {...iconProps} style={{ ...iconProps.style, color: '#1890ff' }} />;
      case 'success':
        return <CheckCircleOutlined {...iconProps} style={{ ...iconProps.style, color: '#52c41a' }} />;
      case 'error':
        return <CloseCircleOutlined {...iconProps} style={{ ...iconProps.style, color: '#ff4d4f' }} />;
      case 'warning':
      default:
        return <ExclamationCircleOutlined {...iconProps} style={{ ...iconProps.style, color: '#faad14' }} />;
    }
  };

  // 处理确定按钮点击
  const handleOk = async () => {
    if (onOk) {
      try {
        await onOk();
      } catch (error) {
        console.error('ConfirmDialog onOk error:', error);
      }
    }
  };

  // 处理取消按钮点击
  const handleCancel = () => {
    onCancel?.();
  };

  return (
    <Modal
      visible={visible}
      title={null}
      footer={null}
      onCancel={handleCancel}
      maskClosable={maskClosable}
      width={width}
      centered={centered}
      zIndex={zIndex}
      className={className}
      closable={false}
    >
      <div className="flex items-start">
        {getIcon()}
        <div className="flex-1">
          {/* 标题 */}
          {title && (
            <div className="text-lg font-medium text-gray-900 mb-3">
              {title}
            </div>
          )}
          
          {/* 内容 */}
          <div className="text-gray-600 mb-6">
            {content}
          </div>
          
          {/* 按钮 */}
          <div className="flex justify-end">
            <Space>
              {showCancel && (
                <Button
                  type={cancelType}
                  onClick={handleCancel}
                  disabled={loading}
                  autoFocus={autoFocusButton === 'cancel'}
                  {...cancelButtonProps}
                >
                  {cancelText}
                </Button>
              )}
              <Button
                type={okType}
                onClick={handleOk}
                loading={loading}
                autoFocus={autoFocusButton === 'ok'}
                {...okButtonProps}
              >
                {okText}
              </Button>
            </Space>
          </div>
        </div>
      </div>
    </Modal>
  );
};

// 便捷调用方法
export const confirm = (props: Omit<ConfirmDialogProps, 'visible'>) => {
  return new Promise<boolean>((resolve) => {
    const modal = Modal.confirm({
      title: props.title,
      content: props.content,
      okText: props.okText || '确定',
      cancelText: props.cancelText || '取消',
      type: props.type || 'warning',
      onOk: async () => {
        try {
          if (props.onOk) {
            await props.onOk();
          }
          resolve(true);
        } catch (error) {
          resolve(false);
        }
      },
      onCancel: () => {
        props.onCancel?.();
        resolve(false);
      },
      ...props,
    });
    
    return modal;
  });
};

export default ConfirmDialog;