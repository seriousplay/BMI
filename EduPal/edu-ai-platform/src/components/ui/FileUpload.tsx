import React, { useState, useCallback } from 'react';
import { 
  Upload, 
  Button, 
  Progress, 
  Space, 
  Typography, 
  Alert, 
  Image,
  Modal,
  message 
} from 'antd';
import { 
  UploadOutlined, 
  InboxOutlined, 
  DeleteOutlined, 
  EyeOutlined,
  DownloadOutlined,
  FileOutlined,
  PictureOutlined,
  VideoCameraOutlined,
  FileTextOutlined,
} from '@ant-design/icons';
import type { UploadProps, UploadFile } from 'antd/es/upload';

const { Text, Link } = Typography;
const { Dragger } = Upload;

interface FileUploadProps {
  accept?: string;
  multiple?: boolean;
  maxCount?: number;
  maxSize?: number; // MB
  listType?: 'text' | 'picture' | 'picture-card' | 'picture-circle';
  dragger?: boolean;
  showUploadList?: boolean;
  disabled?: boolean;
  directory?: boolean;
  
  // 文件类型限制
  allowedTypes?: string[];
  
  // 自定义样式
  className?: string;
  height?: number;
  
  // 事件回调
  onChange?: (fileList: UploadFile[]) => void;
  onPreview?: (file: UploadFile) => void;
  onRemove?: (file: UploadFile) => boolean | Promise<boolean>;
  onDownload?: (file: UploadFile) => void;
  beforeUpload?: (file: File, fileList: File[]) => boolean | Promise<boolean>;
  customRequest?: (options: any) => void;
  
  // 显示配置
  showPreview?: boolean;
  showDownload?: boolean;
  showProgress?: boolean;
  
  // 提示文字
  uploadText?: string;
  uploadHint?: string;
  
  // 默认文件列表
  defaultFileList?: UploadFile[];
  fileList?: UploadFile[];
}

const FileUpload: React.FC<FileUploadProps> = ({
  accept,
  multiple = false,
  maxCount = 1,
  maxSize = 10,
  listType = 'text',
  dragger = false,
  showUploadList = true,
  disabled = false,
  directory = false,
  allowedTypes = [],
  className,
  height = 200,
  onChange,
  onPreview,
  onRemove,
  onDownload,
  beforeUpload,
  customRequest,
  showPreview = true,
  showDownload = true,
  showProgress = true,
  uploadText = '点击上传',
  uploadHint = '支持单个或批量上传',
  defaultFileList = [],
  fileList,
}) => {
  const [previewVisible, setPreviewVisible] = useState(false);
  const [previewImage, setPreviewImage] = useState('');
  const [previewTitle, setPreviewTitle] = useState('');

  // 获取文件图标
  const getFileIcon = (file: UploadFile) => {
    const { type, name } = file;
    
    if (type?.startsWith('image/')) {
      return <PictureOutlined />;
    }
    if (type?.startsWith('video/')) {
      return <VideoCameraOutlined />;
    }
    if (type?.includes('pdf') || name?.endsWith('.pdf')) {
      return <FileTextOutlined />;
    }
    return <FileOutlined />;
  };

  // 文件大小验证
  const validateFileSize = (file: File): boolean => {
    const isLtMaxSize = file.size / 1024 / 1024 < maxSize;
    if (!isLtMaxSize) {
      message.error(`文件大小不能超过 ${maxSize}MB!`);
    }
    return isLtMaxSize;
  };

  // 文件类型验证
  const validateFileType = (file: File): boolean => {
    if (allowedTypes.length === 0) return true;
    
    const isValidType = allowedTypes.some(type => {
      if (type.startsWith('.')) {
        return file.name.toLowerCase().endsWith(type.toLowerCase());
      }
      return file.type.includes(type);
    });
    
    if (!isValidType) {
      message.error(`不支持的文件类型，仅支持: ${allowedTypes.join(', ')}`);
    }
    return isValidType;
  };

  // 上传前验证
  const handleBeforeUpload = useCallback(async (file: File, fileList: File[]) => {
    // 文件大小验证
    if (!validateFileSize(file)) {
      return false;
    }
    
    // 文件类型验证
    if (!validateFileType(file)) {
      return false;
    }
    
    // 自定义验证
    if (beforeUpload) {
      return await beforeUpload(file, fileList);
    }
    
    return true;
  }, [beforeUpload, maxSize, allowedTypes]);

  // 处理预览
  const handlePreview = async (file: UploadFile) => {
    if (onPreview) {
      onPreview(file);
      return;
    }

    if (!file.url && !file.preview) {
      file.preview = await getBase64(file.originFileObj as File);
    }

    setPreviewImage(file.url || file.preview!);
    setPreviewVisible(true);
    setPreviewTitle(file.name || file.url!.substring(file.url!.lastIndexOf('/') + 1));
  };

  // 获取文件 base64
  const getBase64 = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result as string);
      reader.onerror = error => reject(error);
    });
  };

  // 自定义上传列表项
  const customItemRender = (originNode: React.ReactElement, file: UploadFile) => {
    return (
      <div className="flex items-center justify-between p-2 border rounded mb-2">
        <div className="flex items-center space-x-2 flex-1">
          {getFileIcon(file)}
          <div className="flex-1 min-w-0">
            <div className="truncate font-medium">{file.name}</div>
            <div className="text-xs text-gray-500">
              {file.size ? `${(file.size / 1024).toFixed(1)} KB` : ''}
            </div>
            {file.status === 'uploading' && showProgress && (
              <Progress 
                percent={file.percent} 
                size="small" 
                status="active"
                className="mt-1"
              />
            )}
          </div>
        </div>
        
        <Space>
          {showPreview && file.status === 'done' && (
            <Button
              type="text"
              size="small"
              icon={<EyeOutlined />}
              onClick={() => handlePreview(file)}
            />
          )}
          {showDownload && file.status === 'done' && onDownload && (
            <Button
              type="text"
              size="small"
              icon={<DownloadOutlined />}
              onClick={() => onDownload(file)}
            />
          )}
          <Button
            type="text"
            size="small"
            danger
            icon={<DeleteOutlined />}
            onClick={() => onRemove && onRemove(file)}
          />
        </Space>
      </div>
    );
  };

  const uploadProps: UploadProps = {
    name: 'file',
    multiple,
    maxCount,
    accept,
    listType,
    disabled,
    directory,
    showUploadList: showUploadList ? {
      showPreviewIcon: showPreview,
      showDownloadIcon: showDownload,
      showRemoveIcon: true,
    } : false,
    defaultFileList,
    fileList,
    beforeUpload: handleBeforeUpload,
    onChange: ({ fileList }) => onChange?.(fileList),
    onPreview: handlePreview,
    onRemove,
    onDownload,
    customRequest,
    itemRender: listType === 'text' ? customItemRender : undefined,
  };

  const UploadComponent = dragger ? Dragger : Upload;

  const renderUploadArea = () => {
    if (dragger) {
      return (
        <div className="text-center" style={{ minHeight: height }}>
          <p className="ant-upload-drag-icon">
            <InboxOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />
          </p>
          <p className="ant-upload-text">{uploadText}</p>
          <p className="ant-upload-hint">{uploadHint}</p>
          {maxSize && (
            <p className="ant-upload-hint text-xs">
              文件大小限制: {maxSize}MB
            </p>
          )}
        </div>
      );
    }

    return (
      <Button icon={<UploadOutlined />} disabled={disabled}>
        {uploadText}
      </Button>
    );
  };

  return (
    <div className={className}>
      <UploadComponent {...uploadProps}>
        {renderUploadArea()}
      </UploadComponent>
      
      {/* 文件类型提示 */}
      {allowedTypes.length > 0 && (
        <div className="mt-2">
          <Text type="secondary" className="text-xs">
            支持的文件类型: {allowedTypes.join(', ')}
          </Text>
        </div>
      )}
      
      {/* 预览模态框 */}
      <Modal
        visible={previewVisible}
        title={previewTitle}
        footer={null}
        onCancel={() => setPreviewVisible(false)}
      >
        <Image
          alt="preview"
          style={{ width: '100%' }}
          src={previewImage}
        />
      </Modal>
    </div>
  );
};

export default FileUpload;