import React, { useState, useCallback, useEffect, useRef } from 'react';
import {
  Card,
  Tabs,
  Button,
  Space,
  Tooltip,
  Switch,
  Select,
  Input,
  Divider,
  Typography,
  message,
  Modal,
  Spin,
} from 'antd';
import {
  CopyOutlined,
  DownloadOutlined,
  EditOutlined,
  EyeOutlined,
  SaveOutlined,
  UndoOutlined,
  RedoOutlined,
  ExpandOutlined,
  CompressOutlined,
  SettingOutlined,
  ShareAltOutlined,
} from '@ant-design/icons';
import { CodeBlock } from '../ui';

const { TabPane } = Tabs;
const { TextArea } = Input;
const { Text, Title } = Typography;

// 编辑器模式
export type EditorMode = 'view' | 'edit' | 'split';

// 内容格式
export type ContentFormat = 'text' | 'markdown' | 'html' | 'json' | 'code';

// 结果数据接口
export interface ResultData {
  id: string;
  title?: string;
  content: string;
  format: ContentFormat;
  language?: string;
  metadata?: {
    createdAt?: string;
    updatedAt?: string;
    author?: string;
    version?: number;
    tags?: string[];
  };
}

// 编辑历史记录
interface EditHistory {
  content: string;
  timestamp: number;
}

interface ResultEditorProps {
  data?: ResultData;
  mode?: EditorMode;
  readonly?: boolean;
  showToolbar?: boolean;
  showTabs?: boolean;
  showLineNumbers?: boolean;
  autoSave?: boolean;
  autoSaveDelay?: number;
  maxHeight?: number;
  className?: string;
  style?: React.CSSProperties;
  
  // 事件回调
  onSave?: (data: ResultData) => Promise<void>;
  onChange?: (content: string) => void;
  onModeChange?: (mode: EditorMode) => void;
  onFormatChange?: (format: ContentFormat) => void;
  onExport?: (data: ResultData, format: string) => void;
  onShare?: (data: ResultData) => void;
}

const ResultEditor: React.FC<ResultEditorProps> = ({
  data,
  mode: initialMode = 'view',
  readonly = false,
  showToolbar = true,
  showTabs = true,
  showLineNumbers = true,
  autoSave = false,
  autoSaveDelay = 3000,
  maxHeight = 600,
  className,
  style,
  onSave,
  onChange,
  onModeChange,
  onFormatChange,
  onExport,
  onShare,
}) => {
  const [mode, setMode] = useState<EditorMode>(initialMode);
  const [content, setContent] = useState(data?.content || '');
  const [format, setFormat] = useState<ContentFormat>(data?.format || 'text');
  const [language, setLanguage] = useState(data?.language || 'javascript');
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isFullScreen, setIsFullScreen] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  
  // 编辑历史
  const [history, setHistory] = useState<EditHistory[]>([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  
  // 引用
  const autoSaveTimer = useRef<NodeJS.Timeout>();
  const editorRef = useRef<HTMLTextAreaElement>(null);

  // 初始化数据
  useEffect(() => {
    if (data) {
      setContent(data.content);
      setFormat(data.format);
      setLanguage(data.language || 'javascript');
    }
  }, [data]);

  // 自动保存
  useEffect(() => {
    if (autoSave && content !== data?.content && !readonly) {
      if (autoSaveTimer.current) {
        clearTimeout(autoSaveTimer.current);
      }
      
      autoSaveTimer.current = setTimeout(() => {
        handleSave();
      }, autoSaveDelay);
    }

    return () => {
      if (autoSaveTimer.current) {
        clearTimeout(autoSaveTimer.current);
      }
    };
  }, [content, autoSave, autoSaveDelay, data?.content, readonly]);

  // 处理内容变化
  const handleContentChange = useCallback((value: string) => {
    if (readonly) return;
    
    // 添加到历史记录
    if (value !== content) {
      const newHistory = history.slice(0, historyIndex + 1);
      newHistory.push({
        content: value,
        timestamp: Date.now(),
      });
      
      setHistory(newHistory);
      setHistoryIndex(newHistory.length - 1);
    }
    
    setContent(value);
    onChange?.(value);
  }, [content, history, historyIndex, readonly, onChange]);

  // 撤销操作
  const handleUndo = useCallback(() => {
    if (historyIndex > 0) {
      const prevIndex = historyIndex - 1;
      setContent(history[prevIndex].content);
      setHistoryIndex(prevIndex);
    }
  }, [history, historyIndex]);

  // 重做操作
  const handleRedo = useCallback(() => {
    if (historyIndex < history.length - 1) {
      const nextIndex = historyIndex + 1;
      setContent(history[nextIndex].content);
      setHistoryIndex(nextIndex);
    }
  }, [history, historyIndex]);

  // 保存
  const handleSave = useCallback(async () => {
    if (!onSave || readonly) return;
    
    setIsSaving(true);
    try {
      const resultData: ResultData = {
        ...data,
        id: data?.id || Date.now().toString(),
        content,
        format,
        language,
        metadata: {
          ...data?.metadata,
          updatedAt: new Date().toISOString(),
          version: (data?.metadata?.version || 0) + 1,
        },
      };
      
      await onSave(resultData);
      message.success('保存成功');
    } catch (error) {
      message.error('保存失败');
      console.error('Save error:', error);
    } finally {
      setIsSaving(false);
    }
  }, [data, content, format, language, onSave, readonly]);

  // 复制内容
  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(content);
      message.success('内容已复制到剪贴板');
    } catch (error) {
      message.error('复制失败');
    }
  }, [content]);

  // 导出
  const handleExport = useCallback((exportFormat: string) => {
    if (onExport && data) {
      onExport(
        {
          ...data,
          content,
          format,
        },
        exportFormat
      );
    }
  }, [data, content, format, onExport]);

  // 模式切换
  const handleModeChange = useCallback((newMode: EditorMode) => {
    setMode(newMode);
    onModeChange?.(newMode);
  }, [onModeChange]);

  // 格式切换
  const handleFormatChange = useCallback((newFormat: ContentFormat) => {
    setFormat(newFormat);
    onFormatChange?.(newFormat);
  }, [onFormatChange]);

  // 切换编辑状态
  const toggleEdit = useCallback(() => {
    setIsEditing(!isEditing);
  }, [isEditing]);

  // 切换全屏
  const toggleFullScreen = useCallback(() => {
    setIsFullScreen(!isFullScreen);
  }, [isFullScreen]);

  // 渲染内容预览
  const renderPreview = useCallback(() => {
    if (format === 'code') {
      return (
        <CodeBlock
          code={content}
          language={language}
          showLineNumbers={showLineNumbers}
          maxHeight={maxHeight}
        />
      );
    }
    
    if (format === 'markdown') {
      return (
        <div 
          className="prose max-w-none p-4"
          dangerouslySetInnerHTML={{ 
            __html: content // 实际项目中应该使用markdown解析库
          }} 
        />
      );
    }
    
    if (format === 'html') {
      return (
        <div 
          className="p-4"
          dangerouslySetInnerHTML={{ __html: content }} 
        />
      );
    }
    
    if (format === 'json') {
      try {
        const parsed = JSON.parse(content);
        return (
          <CodeBlock
            code={JSON.stringify(parsed, null, 2)}
            language="json"
            showLineNumbers={showLineNumbers}
            maxHeight={maxHeight}
          />
        );
      } catch {
        return (
          <div className="p-4">
            <Text type="danger">无效的JSON格式</Text>
          </div>
        );
      }
    }
    
    // 默认文本格式
    return (
      <div className="p-4 whitespace-pre-wrap font-mono text-sm">
        {content || <Text type="secondary">暂无内容</Text>}
      </div>
    );
  }, [content, format, language, showLineNumbers, maxHeight]);

  // 渲染编辑器
  const renderEditor = useCallback(() => {
    return (
      <TextArea
        ref={editorRef}
        value={content}
        onChange={(e) => handleContentChange(e.target.value)}
        placeholder="请输入内容..."
        style={{ 
          height: maxHeight,
          fontFamily: 'Monaco, Menlo, "Ubuntu Mono", monospace',
          fontSize: '14px',
        }}
        disabled={readonly}
      />
    );
  }, [content, handleContentChange, maxHeight, readonly]);

  // 渲染分屏模式
  const renderSplitView = useCallback(() => {
    return (
      <div className="flex h-full">
        <div className="flex-1 border-r">
          {renderEditor()}
        </div>
        <div className="flex-1">
          {renderPreview()}
        </div>
      </div>
    );
  }, [renderEditor, renderPreview]);

  // 工具栏
  const toolbar = showToolbar && (
    <div className="flex items-center justify-between p-3 border-b bg-gray-50">
      <Space>
        {/* 模式切换 */}
        <Select
          value={mode}
          onChange={handleModeChange}
          size="small"
          disabled={readonly}
        >
          <Select.Option value="view">
            <EyeOutlined /> 预览
          </Select.Option>
          <Select.Option value="edit">
            <EditOutlined /> 编辑
          </Select.Option>
          <Select.Option value="split">
            <span>分屏</span>
          </Select.Option>
        </Select>

        {/* 格式选择 */}
        <Select
          value={format}
          onChange={handleFormatChange}
          size="small"
          style={{ width: 100 }}
        >
          <Select.Option value="text">文本</Select.Option>
          <Select.Option value="markdown">Markdown</Select.Option>
          <Select.Option value="html">HTML</Select.Option>
          <Select.Option value="json">JSON</Select.Option>
          <Select.Option value="code">代码</Select.Option>
        </Select>

        {/* 语言选择（代码格式时显示） */}
        {format === 'code' && (
          <Select
            value={language}
            onChange={setLanguage}
            size="small"
            style={{ width: 120 }}
          >
            <Select.Option value="javascript">JavaScript</Select.Option>
            <Select.Option value="typescript">TypeScript</Select.Option>
            <Select.Option value="python">Python</Select.Option>
            <Select.Option value="java">Java</Select.Option>
            <Select.Option value="html">HTML</Select.Option>
            <Select.Option value="css">CSS</Select.Option>
            <Select.Option value="json">JSON</Select.Option>
          </Select>
        )}
      </Space>

      <Space>
        {/* 历史操作 */}
        {mode === 'edit' && !readonly && (
          <>
            <Tooltip title="撤销">
              <Button
                size="small"
                icon={<UndoOutlined />}
                onClick={handleUndo}
                disabled={historyIndex <= 0}
              />
            </Tooltip>
            <Tooltip title="重做">
              <Button
                size="small"
                icon={<RedoOutlined />}
                onClick={handleRedo}
                disabled={historyIndex >= history.length - 1}
              />
            </Tooltip>
          </>
        )}

        {/* 操作按钮 */}
        <Tooltip title="复制">
          <Button
            size="small"
            icon={<CopyOutlined />}
            onClick={handleCopy}
          />
        </Tooltip>

        <Tooltip title="导出">
          <Button
            size="small"
            icon={<DownloadOutlined />}
            onClick={() => handleExport('txt')}
          />
        </Tooltip>

        {onShare && (
          <Tooltip title="分享">
            <Button
              size="small"
              icon={<ShareAltOutlined />}
              onClick={() => data && onShare(data)}
            />
          </Tooltip>
        )}

        {!readonly && onSave && (
          <Button
            size="small"
            type="primary"
            icon={<SaveOutlined />}
            onClick={handleSave}
            loading={isSaving}
          >
            保存
          </Button>
        )}

        <Tooltip title={isFullScreen ? '退出全屏' : '全屏'}>
          <Button
            size="small"
            icon={isFullScreen ? <CompressOutlined /> : <ExpandOutlined />}
            onClick={toggleFullScreen}
          />
        </Tooltip>
      </Space>
    </div>
  );

  // 主要内容
  const mainContent = () => {
    switch (mode) {
      case 'edit':
        return renderEditor();
      case 'split':
        return renderSplitView();
      case 'view':
      default:
        return renderPreview();
    }
  };

  const containerClass = `result-editor ${isFullScreen ? 'fixed inset-0 z-50 bg-white' : ''} ${className || ''}`;

  return (
    <div className={containerClass} style={style}>
      <Card
        className="h-full"
        bodyStyle={{ 
          padding: 0, 
          height: isFullScreen ? 'calc(100vh - 64px)' : `${maxHeight + 100}px`,
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {toolbar}
        
        <div className="flex-1 overflow-hidden">
          {showTabs ? (
            <Tabs
              defaultActiveKey="content"
              className="h-full"
              tabBarStyle={{ margin: 0, paddingLeft: 16 }}
            >
              <TabPane tab="内容" key="content" className="h-full">
                {mainContent()}
              </TabPane>
              {data?.metadata && (
                <TabPane tab="元信息" key="metadata">
                  <div className="p-4">
                    <Space direction="vertical" className="w-full">
                      {data.metadata.createdAt && (
                        <div>
                          <Text strong>创建时间：</Text>
                          <Text>{new Date(data.metadata.createdAt).toLocaleString()}</Text>
                        </div>
                      )}
                      {data.metadata.updatedAt && (
                        <div>
                          <Text strong>更新时间：</Text>
                          <Text>{new Date(data.metadata.updatedAt).toLocaleString()}</Text>
                        </div>
                      )}
                      {data.metadata.version && (
                        <div>
                          <Text strong>版本：</Text>
                          <Text>v{data.metadata.version}</Text>
                        </div>
                      )}
                    </Space>
                  </div>
                </TabPane>
              )}
            </Tabs>
          ) : (
            mainContent()
          )}
        </div>
      </Card>
    </div>
  );
};

export default ResultEditor;