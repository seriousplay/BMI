import React, { useState, useCallback, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Progress,
  Button,
  Space,
  Alert,
  Divider,
  Tabs,
  Typography,
  Tag,
  Tooltip,
  Modal,
  message,
  Spin,
  Result,
  Steps,
  Timeline
} from 'antd';
import {
  PlayCircleOutlined,
  PauseCircleOutlined,
  ReloadOutlined,
  DownloadOutlined,
  ShareAltOutlined,
  StarOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  RobotOutlined
} from '@ant-design/icons';
import { getToolDefinition, EduTool } from '@/lib/tools/toolDefinitions';
import { getToolCategoryConfig } from '@/lib/tools/toolCategories';
import useToolExecution, { ExecutionStep } from './hooks/useToolExecution';
import ToolForm from './ToolForm';
import ToolResult from './ToolResult';

const { Title, Text } = Typography;
const { TabPane } = Tabs;
const { Step } = Steps;

interface ToolExecutorProps {
  toolId: string;
  onResult?: (result: any) => void;
  onError?: (error: string) => void;
  className?: string;
  defaultTab?: string;
  showHeader?: boolean;
  embedded?: boolean;
}

export const ToolExecutor: React.FC<ToolExecutorProps> = ({
  toolId,
  onResult,
  onError,
  className,
  defaultTab = 'input',
  showHeader = true,
  embedded = false
}) => {
  const [activeTab, setActiveTab] = useState(defaultTab);
  const [formValues, setFormValues] = useState<Record<string, any>>({});
  const [showExecutionDetails, setShowExecutionDetails] = useState(false);

  // 获取工具定义
  const tool = getToolDefinition(toolId);
  const categoryConfig = tool ? getToolCategoryConfig(tool.category) : undefined;

  // 工具执行Hook
  const {
    isExecuting,
    progress,
    currentStep,
    error,
    result,
    executeToolWithInput,
    cancelExecution,
    retry,
    resetState,
    executionDuration,
    canCancel,
    canRetry
  } = useToolExecution();

  // 处理表单提交
  const handleSubmit = useCallback(async (values: Record<string, any>) => {
    try {
      setActiveTab('result');
      const executionResult = await executeToolWithInput(toolId, values, {
        enableCache: true,
        timeout: 60000,
        onProgress: (step, progress) => {
          console.log(`执行步骤: ${step}, 进度: ${progress}%`);
        }
      });
      
      onResult?.(executionResult);
      message.success('工具执行成功！');
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '未知错误';
      onError?.(errorMessage);
      console.error('工具执行失败:', err);
    }
  }, [toolId, executeToolWithInput, onResult, onError]);

  // 处理重试
  const handleRetry = useCallback(async () => {
    if (Object.keys(formValues).length === 0) {
      message.warning('请先填写表单信息');
      setActiveTab('input');
      return;
    }

    try {
      await retry(toolId, formValues);
      message.success('重试执行成功！');
    } catch (err) {
      console.error('重试失败:', err);
    }
  }, [retry, toolId, formValues]);

  // 处理取消
  const handleCancel = useCallback(() => {
    Modal.confirm({
      title: '确认取消',
      content: '确定要取消当前正在执行的任务吗？',
      okText: '确定取消',
      cancelText: '继续执行',
      onOk: () => {
        cancelExecution();
        setActiveTab('input');
      }
    });
  }, [cancelExecution]);

  // 处理重置
  const handleReset = useCallback(() => {
    resetState();
    setFormValues({});
    setActiveTab('input');
  }, [resetState]);

  // 表单值变化处理
  const handleFormValuesChange = useCallback((changedValues: Record<string, any>, allValues: Record<string, any>) => {
    setFormValues(allValues);
  }, []);

  // 如果工具不存在
  if (!tool) {
    return (
      <Result
        status="404"
        title="工具不存在"
        subTitle={`无法找到ID为 "${toolId}" 的工具`}
        extra={
          <Button type="primary" onClick={() => window.history.back()}>
            返回上页
          </Button>
        }
      />
    );
  }

  // 执行步骤映射
  const stepMapping: Record<string, number> = {
    'validating': 0,
    'preparing': 1,
    'rendering_prompt': 2,
    'calling_api': 3,
    'processing_result': 4,
    'completed': 5
  };

  const currentStepIndex = stepMapping[currentStep] || 0;

  // 渲染工具头部
  const renderHeader = () => {
    if (!showHeader) return null;

    return (
      <Card className="tool-header" style={{ marginBottom: 16 }}>
        <Row gutter={16} align="middle">
          <Col flex="auto">
            <Space direction="vertical" size={4}>
              <Space align="center">
                <div 
                  style={{ 
                    width: 32, 
                    height: 32, 
                    borderRadius: 8, 
                    background: categoryConfig?.gradient || '#1890ff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'white'
                  }}
                >
                  <RobotOutlined />
                </div>
                <div>
                  <Title level={4} style={{ margin: 0 }}>
                    {tool.name}
                  </Title>
                  <Text type="secondary">{tool.description}</Text>
                </div>
              </Space>
              <Space>
                <Tag color={categoryConfig?.color}>{categoryConfig?.label}</Tag>
                <Tag icon={<ClockCircleOutlined />}>{tool.estimatedTime}</Tag>
                <Tag>版本 {tool.version}</Tag>
              </Space>
            </Space>
          </Col>
          <Col>
            <Space>
              {!embedded && (
                <>
                  <Tooltip title="收藏工具">
                    <Button icon={<StarOutlined />} />
                  </Tooltip>
                  <Tooltip title="分享工具">
                    <Button icon={<ShareAltOutlined />} />
                  </Tooltip>
                </>
              )}
            </Space>
          </Col>
        </Row>
      </Card>
    );
  };

  // 渲染执行状态
  const renderExecutionStatus = () => {
    if (!isExecuting && !result && !error) return null;

    return (
      <Card size="small" style={{ marginBottom: 16 }}>
        <Row gutter={16} align="middle">
          <Col flex="auto">
            <Space direction="vertical" size={8} style={{ width: '100%' }}>
              <Row justify="space-between" align="middle">
                <Col>
                  <Text strong>
                    {isExecuting ? '正在执行...' : result ? '执行完成' : '执行失败'}
                  </Text>
                </Col>
                <Col>
                  <Space>
                    {executionDuration > 0 && (
                      <Text type="secondary">
                        耗时: {Math.round(executionDuration / 1000)}秒
                      </Text>
                    )}
                    <Button
                      size="small"
                      type="link"
                      onClick={() => setShowExecutionDetails(!showExecutionDetails)}
                    >
                      {showExecutionDetails ? '隐藏' : '显示'}详情
                    </Button>
                  </Space>
                </Col>
              </Row>
              
              <Progress 
                percent={progress} 
                status={error ? 'exception' : isExecuting ? 'active' : 'success'}
                showInfo={isExecuting}
              />
              
              {currentStep && (
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  {currentStep}
                </Text>
              )}
            </Space>
          </Col>
          <Col>
            <Space>
              {canCancel && (
                <Button
                  danger
                  icon={<PauseCircleOutlined />}
                  onClick={handleCancel}
                >
                  取消
                </Button>
              )}
              {canRetry && (
                <Button
                  icon={<ReloadOutlined />}
                  onClick={handleRetry}
                >
                  重试
                </Button>
              )}
            </Space>
          </Col>
        </Row>

        {/* 执行详情 */}
        {showExecutionDetails && (
          <>
            <Divider />
            <Steps 
              current={currentStepIndex} 
              status={error ? 'error' : 'process'}
              size="small"
            >
              <Step title="验证参数" />
              <Step title="准备环境" />
              <Step title="生成提示词" />
              <Step title="调用AI服务" />
              <Step title="处理结果" />
              <Step title="完成" />
            </Steps>
          </>
        )}
      </Card>
    );
  };

  // 渲染标签页内容
  const renderTabContent = () => {
    switch (activeTab) {
      case 'input':
        return (
          <ToolForm
            tool={tool}
            onSubmit={handleSubmit}
            onValuesChange={handleFormValuesChange}
            loading={isExecuting}
            initialValues={formValues}
          />
        );

      case 'result':
        if (isExecuting) {
          return (
            <div style={{ textAlign: 'center', padding: '60px 20px' }}>
              <Spin size="large" />
              <div style={{ marginTop: 16 }}>
                <Title level={4}>AI正在为您生成内容...</Title>
                <Text type="secondary">请稍候，这通常需要 {tool.estimatedTime}</Text>
              </div>
            </div>
          );
        }

        if (error) {
          return (
            <Result
              status="error"
              title="执行失败"
              subTitle={error}
              extra={[
                <Button key="retry" type="primary" onClick={handleRetry}>
                  重试
                </Button>,
                <Button key="back" onClick={() => setActiveTab('input')}>
                  返回编辑
                </Button>
              ]}
            />
          );
        }

        if (result) {
          return (
            <ToolResult
              result={result}
              tool={tool}
              onRegenerate={() => handleRetry()}
              onEdit={() => setActiveTab('input')}
            />
          );
        }

        return (
          <div style={{ textAlign: 'center', padding: '60px 20px' }}>
            <RobotOutlined style={{ fontSize: '48px', color: '#d9d9d9' }} />
            <Title level={4} type="secondary">尚未开始执行</Title>
            <Text type="secondary">请先在输入标签页填写相关信息</Text>
          </div>
        );

      case 'examples':
        return (
          <Card>
            <Title level={5}>使用示例</Title>
            {tool.examples && tool.examples.length > 0 ? (
              <Timeline>
                {tool.examples.map((example, index) => (
                  <Timeline.Item
                    key={index}
                    dot={<CheckCircleOutlined style={{ color: '#52c41a' }} />}
                  >
                    <Card size="small">
                      <Title level={5}>{example.title}</Title>
                      {example.description && (
                        <Text type="secondary">{example.description}</Text>
                      )}
                      <Divider />
                      <Row gutter={16}>
                        <Col span={12}>
                          <Text strong>输入示例:</Text>
                          <pre style={{ 
                            background: '#fafafa', 
                            padding: '8px', 
                            borderRadius: '4px',
                            fontSize: '12px',
                            marginTop: '8px'
                          }}>
                            {JSON.stringify(example.input, null, 2)}
                          </pre>
                        </Col>
                        <Col span={12}>
                          <Text strong>输出示例:</Text>
                          <div style={{
                            background: '#fafafa',
                            padding: '8px',
                            borderRadius: '4px',
                            fontSize: '12px',
                            marginTop: '8px',
                            maxHeight: '200px',
                            overflow: 'auto'
                          }}>
                            {example.output}
                          </div>
                        </Col>
                      </Row>
                      <div style={{ marginTop: 12 }}>
                        <Button
                          size="small"
                          onClick={() => {
                            setFormValues(example.input);
                            setActiveTab('input');
                            message.success('示例已载入表单');
                          }}
                        >
                          使用此示例
                        </Button>
                      </div>
                    </Card>
                  </Timeline.Item>
                ))}
              </Timeline>
            ) : (
              <Result
                icon={<ExclamationCircleOutlined />}
                title="暂无示例"
                subTitle="该工具还没有配置使用示例"
              />
            )}
          </Card>
        );

      default:
        return null;
    }
  };

  return (
    <div className={`tool-executor ${className}`}>
      {renderHeader()}
      {renderExecutionStatus()}
      
      <Card>
        <Tabs 
          activeKey={activeTab} 
          onChange={setActiveTab}
          size="large"
        >
          <TabPane 
            tab={
              <Space>
                <PlayCircleOutlined />
                输入参数
              </Space>
            } 
            key="input" 
          />
          <TabPane 
            tab={
              <Space>
                <CheckCircleOutlined />
                执行结果
                {result && <Tag color="green">已完成</Tag>}
                {error && <Tag color="red">失败</Tag>}
                {isExecuting && <Tag color="blue">执行中</Tag>}
              </Space>
            } 
            key="result" 
          />
          {tool.examples && tool.examples.length > 0 && (
            <TabPane 
              tab={
                <Space>
                  <RobotOutlined />
                  使用示例
                </Space>
              } 
              key="examples" 
            />
          )}
        </Tabs>

        <div style={{ marginTop: 16 }}>
          {renderTabContent()}
        </div>
      </Card>

      {/* 操作按钮 */}
      {!embedded && (result || error) && (
        <Card style={{ marginTop: 16 }}>
          <Row justify="center">
            <Space size="large">
              <Button 
                size="large" 
                onClick={handleReset}
              >
                重新开始
              </Button>
              {result && (
                <Button 
                  type="primary" 
                  size="large"
                  icon={<DownloadOutlined />}
                >
                  导出结果
                </Button>
              )}
            </Space>
          </Row>
        </Card>
      )}
    </div>
  );
};

export default ToolExecutor;