import React, { useState, useCallback, useRef } from 'react';
import {
  Card,
  Typography,
  Button,
  Space,
  Dropdown,
  Modal,
  Input,
  Switch,
  Row,
  Col,
  Tooltip,
  message,
  Alert,
  Divider,
  Tag,
  Rate,
  Progress,
  Spin
} from 'antd';
import {
  DownloadOutlined,
  EditOutlined,
  CopyOutlined,
  ShareAltOutlined,
  PrinterOutlined,
  SaveOutlined,
  ReloadOutlined,
  StarOutlined,
  MoreOutlined,
  FullscreenOutlined,
  CheckCircleOutlined
} from '@ant-design/icons';
import { EduTool } from '@/lib/tools/toolDefinitions';

const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;

interface ToolResultProps {
  result: {
    content: string;
    metadata?: {
      generatedAt: string;
      processingTime: number;
      tokensUsed?: number;
      model?: string;
    };
    format: 'text' | 'markdown' | 'html' | 'json';
  };
  tool: EduTool;
  onRegenerate?: () => void;
  onEdit?: () => void;
  onSave?: (content: string) => void;
  onRate?: (rating: number, comment?: string) => void;
  className?: string;
  editable?: boolean;
}

export const ToolResult: React.FC<ToolResultProps> = ({
  result,
  tool,
  onRegenerate,
  onEdit,
  onSave,
  onRate,
  className,
  editable = true
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState(result.content);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [showRatingModal, setShowRatingModal] = useState(false);
  const [rating, setRating] = useState(0);
  const [ratingComment, setRatingComment] = useState('');
  const contentRef = useRef<HTMLDivElement>(null);

  // 处理内容编辑
  const handleSaveEdit = useCallback(async () => {
    if (!editedContent.trim()) {
      message.error('内容不能为空');
      return;
    }

    setIsSaving(true);
    try {
      await onSave?.(editedContent);
      setIsEditing(false);
      message.success('内容保存成功');
    } catch (error) {
      message.error('保存失败，请重试');
    } finally {
      setIsSaving(false);
    }
  }, [editedContent, onSave]);

  // 取消编辑
  const handleCancelEdit = useCallback(() => {
    setEditedContent(result.content);
    setIsEditing(false);
  }, [result.content]);

  // 复制内容
  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(result.content);
      message.success('内容已复制到剪贴板');
    } catch (error) {
      message.error('复制失败');
    }
  }, [result.content]);

  // 导出功能
  const handleExport = useCallback((format: 'txt' | 'md' | 'docx' | 'pdf') => {
    const fileName = `${tool.name}_${new Date().toISOString().slice(0, 10)}.${format}`;
    const content = isEditing ? editedContent : result.content;

    switch (format) {
      case 'txt':
        const txtBlob = new Blob([content], { type: 'text/plain;charset=utf-8' });
        downloadBlob(txtBlob, fileName);
        break;

      case 'md':
        const mdBlob = new Blob([content], { type: 'text/markdown;charset=utf-8' });
        downloadBlob(mdBlob, fileName);
        break;

      case 'docx':
        // 简化的Word导出，实际应用中可能需要使用docx库
        const docxContent = `<html><body><pre>${content}</pre></body></html>`;
        const docxBlob = new Blob([docxContent], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
        downloadBlob(docxBlob, fileName);
        break;

      case 'pdf':
        // PDF导出需要额外的库支持，这里提供基础实现
        message.info('PDF导出功能开发中');
        break;

      default:
        message.error('不支持的导出格式');
    }
  }, [tool.name, result.content, editedContent, isEditing]);

  // 下载Blob文件
  const downloadBlob = useCallback((blob: Blob, filename: string) => {
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    message.success(`文件已下载：${filename}`);
  }, []);

  // 打印内容
  const handlePrint = useCallback(() => {
    const printWindow = window.open('', '_blank');
    if (printWindow) {
      const content = isEditing ? editedContent : result.content;
      printWindow.document.write(`
        <html>
          <head>
            <title>${tool.name} - 生成结果</title>
            <style>
              body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; line-height: 1.6; margin: 20px; }
              pre { white-space: pre-wrap; word-wrap: break-word; }
              .header { border-bottom: 1px solid #ccc; padding-bottom: 10px; margin-bottom: 20px; }
              .metadata { color: #666; font-size: 12px; margin-top: 20px; }
            </style>
          </head>
          <body>
            <div class="header">
              <h1>${tool.name}</h1>
              <p>${tool.description}</p>
            </div>
            <pre>${content}</pre>
            <div class="metadata">
              <p>生成时间：${result.metadata?.generatedAt || new Date().toISOString()}</p>
              <p>处理时间：${result.metadata?.processingTime || 0}ms</p>
            </div>
          </body>
        </html>
      `);
      printWindow.document.close();
      printWindow.print();
    }
  }, [tool, result, editedContent, isEditing]);

  // 分享内容
  const handleShare = useCallback(async () => {
    const content = isEditing ? editedContent : result.content;
    const shareData = {
      title: `${tool.name} - 生成结果`,
      text: content.substring(0, 200) + (content.length > 200 ? '...' : ''),
      url: window.location.href
    };

    if (navigator.share && navigator.canShare?.(shareData)) {
      try {
        await navigator.share(shareData);
        message.success('分享成功');
      } catch (error) {
        if ((error as Error).name !== 'AbortError') {
          handleCopy(); // 降级到复制功能
        }
      }
    } else {
      handleCopy(); // 降级到复制功能
    }
  }, [tool, result.content, editedContent, isEditing, handleCopy]);

  // 提交评分
  const handleSubmitRating = useCallback(async () => {
    if (rating === 0) {
      message.error('请选择评分');
      return;
    }

    try {
      await onRate?.(rating, ratingComment);
      setShowRatingModal(false);
      setRating(0);
      setRatingComment('');
      message.success('评分提交成功');
    } catch (error) {
      message.error('评分提交失败');
    }
  }, [rating, ratingComment, onRate]);

  // 导出菜单项
  const exportMenuItems = [
    {
      key: 'txt',
      label: '导出为文本文件 (.txt)',
      icon: <DownloadOutlined />,
      onClick: () => handleExport('txt')
    },
    {
      key: 'md',
      label: '导出为Markdown (.md)',
      icon: <DownloadOutlined />,
      onClick: () => handleExport('md')
    },
    {
      key: 'docx',
      label: '导出为Word文档 (.docx)',
      icon: <DownloadOutlined />,
      onClick: () => handleExport('docx')
    },
    {
      key: 'pdf',
      label: '导出为PDF (.pdf)',
      icon: <DownloadOutlined />,
      onClick: () => handleExport('pdf')
    }
  ];

  // 更多操作菜单
  const moreMenuItems = [
    {
      key: 'fullscreen',
      label: '全屏查看',
      icon: <FullscreenOutlined />,
      onClick: () => setIsFullscreen(true)
    },
    {
      key: 'print',
      label: '打印内容',
      icon: <PrinterOutlined />,
      onClick: handlePrint
    },
    {
      key: 'share',
      label: '分享内容',
      icon: <ShareAltOutlined />,
      onClick: handleShare
    },
    {
      key: 'rate',
      label: '评价工具',
      icon: <StarOutlined />,
      onClick: () => setShowRatingModal(true)
    }
  ];

  // 渲染内容
  const renderContent = () => {
    const content = isEditing ? editedContent : result.content;

    if (isEditing) {
      return (
        <TextArea
          value={editedContent}
          onChange={(e) => setEditedContent(e.target.value)}
          rows={20}
          style={{ fontFamily: 'Consolas, Monaco, monospace' }}
          placeholder="编辑生成的内容..."
        />
      );
    }

    switch (result.format) {
      case 'markdown':
        return (
          <div 
            ref={contentRef}
            style={{ 
              whiteSpace: 'pre-wrap',
              lineHeight: 1.6,
              fontFamily: 'Consolas, Monaco, monospace'
            }}
          >
            {content}
          </div>
        );

      case 'html':
        return (
          <div 
            ref={contentRef}
            dangerouslySetInnerHTML={{ __html: content }}
            style={{ lineHeight: 1.6 }}
          />
        );

      case 'json':
        return (
          <pre 
            ref={contentRef}
            style={{ 
              background: '#f5f5f5',
              padding: '16px',
              borderRadius: '6px',
              overflow: 'auto',
              fontSize: '13px',
              fontFamily: 'Consolas, Monaco, monospace'
            }}
          >
            {JSON.stringify(JSON.parse(content), null, 2)}
          </pre>
        );

      default:
        return (
          <pre 
            ref={contentRef}
            style={{ 
              whiteSpace: 'pre-wrap',
              lineHeight: 1.6,
              fontFamily: 'Consolas, Monaco, monospace',
              margin: 0
            }}
          >
            {content}
          </pre>
        );
    }
  };

  // 渲染元数据
  const renderMetadata = () => {
    if (!result.metadata) return null;

    return (
      <Card size="small" style={{ marginTop: 16 }}>
        <Row gutter={16}>
          <Col span={6}>
            <Text type="secondary">生成时间</Text>
            <div>{new Date(result.metadata.generatedAt).toLocaleString()}</div>
          </Col>
          <Col span={6}>
            <Text type="secondary">处理时间</Text>
            <div>{result.metadata.processingTime}ms</div>
          </Col>
          {result.metadata.tokensUsed && (
            <Col span={6}>
              <Text type="secondary">Token使用</Text>
              <div>{result.metadata.tokensUsed}</div>
            </Col>
          )}
          {result.metadata.model && (
            <Col span={6}>
              <Text type="secondary">AI模型</Text>
              <div>{result.metadata.model}</div>
            </Col>
          )}
        </Row>
      </Card>
    );
  };

  return (
    <>
      <div className={`tool-result ${className}`}>
        {/* 结果头部 */}
        <Card>
          <Row justify="space-between" align="middle" style={{ marginBottom: 16 }}>
            <Col>
              <Space>
                <CheckCircleOutlined style={{ color: '#52c41a', fontSize: '18px' }} />
                <Title level={4} style={{ margin: 0 }}>
                  生成完成
                </Title>
                <Tag color="green">
                  {result.format.toUpperCase()}
                </Tag>
              </Space>
            </Col>
            <Col>
              <Space>
                {editable && !isEditing && (
                  <Button
                    icon={<EditOutlined />}
                    onClick={() => setIsEditing(true)}
                  >
                    编辑
                  </Button>
                )}
                {isEditing && (
                  <>
                    <Button
                      onClick={handleCancelEdit}
                    >
                      取消
                    </Button>
                    <Button
                      type="primary"
                      icon={<SaveOutlined />}
                      loading={isSaving}
                      onClick={handleSaveEdit}
                    >
                      保存
                    </Button>
                  </>
                )}
                {!isEditing && (
                  <>
                    <Button
                      icon={<CopyOutlined />}
                      onClick={handleCopy}
                    >
                      复制
                    </Button>
                    <Dropdown
                      menu={{ items: exportMenuItems }}
                      placement="bottomRight"
                    >
                      <Button icon={<DownloadOutlined />}>
                        导出
                      </Button>
                    </Dropdown>
                    <Dropdown
                      menu={{ items: moreMenuItems }}
                      placement="bottomRight"
                    >
                      <Button icon={<MoreOutlined />} />
                    </Dropdown>
                  </>
                )}
              </Space>
            </Col>
          </Row>

          <Divider />

          {/* 主要内容区域 */}
          <div style={{ minHeight: '200px', maxHeight: '600px', overflow: 'auto' }}>
            {renderContent()}
          </div>

          {/* 元数据信息 */}
          {renderMetadata()}

          {/* 操作区域 */}
          <div style={{ marginTop: 16, textAlign: 'center' }}>
            <Space size="large">
              {onRegenerate && (
                <Button
                  icon={<ReloadOutlined />}
                  onClick={onRegenerate}
                  size="large"
                >
                  重新生成
                </Button>
              )}
              {onEdit && (
                <Button
                  icon={<EditOutlined />}
                  onClick={onEdit}
                  size="large"
                >
                  修改输入
                </Button>
              )}
            </Space>
          </div>
        </Card>
      </div>

      {/* 全屏模态框 */}
      <Modal
        title={tool.name}
        open={isFullscreen}
        onCancel={() => setIsFullscreen(false)}
        width="90vw"
        style={{ top: 20 }}
        footer={[
          <Button key="close" onClick={() => setIsFullscreen(false)}>
            关闭
          </Button>,
          <Button key="copy" icon={<CopyOutlined />} onClick={handleCopy}>
            复制
          </Button>,
          <Dropdown key="export" menu={{ items: exportMenuItems }} placement="topRight">
            <Button icon={<DownloadOutlined />}>
              导出
            </Button>
          </Dropdown>
        ]}
      >
        <div style={{ maxHeight: '70vh', overflow: 'auto' }}>
          {renderContent()}
        </div>
      </Modal>

      {/* 评分模态框 */}
      <Modal
        title="为这个工具评分"
        open={showRatingModal}
        onCancel={() => {
          setShowRatingModal(false);
          setRating(0);
          setRatingComment('');
        }}
        onOk={handleSubmitRating}
        okText="提交评分"
        cancelText="取消"
      >
        <Space direction="vertical" style={{ width: '100%' }} size="large">
          <div style={{ textAlign: 'center' }}>
            <Title level={4}>{tool.name}</Title>
            <Text type="secondary">{tool.description}</Text>
          </div>
          
          <div style={{ textAlign: 'center' }}>
            <Text>请为这个工具的表现评分：</Text>
            <div style={{ marginTop: 16 }}>
              <Rate 
                value={rating} 
                onChange={setRating}
                style={{ fontSize: '24px' }}
              />
            </div>
          </div>

          <div>
            <Text>评价内容（可选）：</Text>
            <TextArea
              value={ratingComment}
              onChange={(e) => setRatingComment(e.target.value)}
              rows={3}
              placeholder="请描述您对这个工具的使用体验..."
              maxLength={500}
              showCount
            />
          </div>
        </Space>
      </Modal>
    </>
  );
};

export default ToolResult;