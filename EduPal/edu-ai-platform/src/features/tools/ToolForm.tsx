import React, { useState, useCallback, useEffect } from 'react';
import {
  Form,
  Input,
  Select,
  Switch,
  InputNumber,
  Button,
  Card,
  Divider,
  Space,
  Alert,
  Tooltip,
  Badge,
  Tag,
  Typography,
  Row,
  Col,
  Collapse
} from 'antd';
import {
  InfoCircleOutlined,
  QuestionCircleOutlined,
  BulbOutlined,
  ReloadOutlined,
  SaveOutlined,
  HistoryOutlined
} from '@ant-design/icons';
import { EduTool, validateToolInput } from '@/lib/tools/toolDefinitions';

const { TextArea } = Input;
const { Option } = Select;
const { Title, Text } = Typography;
const { Panel } = Collapse;

interface ToolFormProps {
  tool: EduTool;
  initialValues?: Record<string, any>;
  onSubmit: (values: Record<string, any>) => void;
  onValuesChange?: (changedValues: Record<string, any>, allValues: Record<string, any>) => void;
  loading?: boolean;
  disabled?: boolean;
  showPreview?: boolean;
  savedTemplates?: Array<{
    id: string;
    name: string;
    values: Record<string, any>;
    createdAt: string;
  }>;
  onSaveTemplate?: (name: string, values: Record<string, any>) => void;
  onLoadTemplate?: (templateId: string) => void;
}

export const ToolForm: React.FC<ToolFormProps> = ({
  tool,
  initialValues = {},
  onSubmit,
  onValuesChange,
  loading = false,
  disabled = false,
  showPreview = true,
  savedTemplates = [],
  onSaveTemplate,
  onLoadTemplate
}) => {
  const [form] = Form.useForm();
  const [validationErrors, setValidationErrors] = useState<string[]>([]);
  const [showOptionalFields, setShowOptionalFields] = useState(false);
  const [formValues, setFormValues] = useState<Record<string, any>>(initialValues);
  const [saveTemplateModalVisible, setSaveTemplateModalVisible] = useState(false);

  // 表单字段配置
  const { properties, required } = tool.inputSchema;

  // 处理表单提交
  const handleSubmit = useCallback((values: Record<string, any>) => {
    const validation = validateToolInput(tool.id, values);
    
    if (!validation.isValid) {
      setValidationErrors(validation.errors);
      return;
    }

    setValidationErrors([]);
    onSubmit(values);
  }, [tool.id, onSubmit]);

  // 处理表单值变化
  const handleValuesChange = useCallback((changedValues: Record<string, any>, allValues: Record<string, any>) => {
    setFormValues(allValues);
    onValuesChange?.(changedValues, allValues);
  }, [onValuesChange]);

  // 重置表单
  const handleReset = useCallback(() => {
    form.resetFields();
    setFormValues({});
    setValidationErrors([]);
  }, [form]);

  // 加载模板
  const handleLoadTemplate = useCallback((templateId: string) => {
    const template = savedTemplates.find(t => t.id === templateId);
    if (template) {
      form.setFieldsValue(template.values);
      setFormValues(template.values);
      onLoadTemplate?.(templateId);
    }
  }, [savedTemplates, form, onLoadTemplate]);

  // 渲染表单字段
  const renderFormField = (fieldName: string, fieldSchema: any) => {
    const isRequired = required.includes(fieldName);
    const isOptional = !isRequired;

    // 如果是可选字段但不显示可选字段，则不渲染
    if (isOptional && !showOptionalFields) {
      return null;
    }

    const baseProps = {
      disabled: disabled || loading,
      placeholder: fieldSchema.placeholder || `请输入${fieldSchema.title}`,
    };

    let fieldComponent;

    switch (fieldSchema.type) {
      case 'string':
        if (fieldSchema.enum) {
          // 下拉选择
          fieldComponent = (
            <Select {...baseProps} allowClear={!isRequired}>
              {fieldSchema.enum.map((option: string) => (
                <Option key={option} value={option}>
                  {option}
                </Option>
              ))}
            </Select>
          );
        } else if (fieldSchema.multiline) {
          // 多行文本
          fieldComponent = (
            <TextArea
              {...baseProps}
              rows={4}
              maxLength={fieldSchema.maxLength}
              showCount={!!fieldSchema.maxLength}
            />
          );
        } else {
          // 单行文本
          fieldComponent = (
            <Input
              {...baseProps}
              maxLength={fieldSchema.maxLength}
              showCount={!!fieldSchema.maxLength}
            />
          );
        }
        break;

      case 'number':
        fieldComponent = (
          <InputNumber
            {...baseProps}
            style={{ width: '100%' }}
            min={fieldSchema.minimum}
            max={fieldSchema.maximum}
          />
        );
        break;

      case 'boolean':
        fieldComponent = (
          <Switch disabled={disabled || loading} />
        );
        break;

      case 'array':
        if (fieldSchema.items?.enum) {
          // 多选
          fieldComponent = (
            <Select
              {...baseProps}
              mode="multiple"
              allowClear
            >
              {fieldSchema.items.enum.map((option: string) => (
                <Option key={option} value={option}>
                  {option}
                </Option>
              ))}
            </Select>
          );
        } else {
          // 简单数组输入
          fieldComponent = (
            <Select
              {...baseProps}
              mode="tags"
              placeholder={`请输入${fieldSchema.title}，按回车添加`}
            />
          );
        }
        break;

      default:
        fieldComponent = <Input {...baseProps} />;
    }

    return (
      <Col xs={24} sm={24} md={fieldSchema.multiline ? 24 : 12} key={fieldName}>
        <Form.Item
          name={fieldName}
          label={
            <Space>
              <span>{fieldSchema.title}</span>
              {isRequired && <span style={{ color: '#ff4d4f' }}>*</span>}
              {fieldSchema.description && (
                <Tooltip title={fieldSchema.description}>
                  <QuestionCircleOutlined style={{ color: '#8c8c8c' }} />
                </Tooltip>
              )}
            </Space>
          }
          rules={[
            {
              required: isRequired,
              message: `请输入${fieldSchema.title}`
            },
            {
              min: fieldSchema.minLength,
              message: `最少输入${fieldSchema.minLength}个字符`
            },
            {
              max: fieldSchema.maxLength,
              message: `最多输入${fieldSchema.maxLength}个字符`
            },
            {
              pattern: fieldSchema.pattern ? new RegExp(fieldSchema.pattern) : undefined,
              message: `格式不正确`
            }
          ]}
          extra={fieldSchema.description}
        >
          {fieldComponent}
        </Form.Item>
      </Col>
    );
  };

  // 计算必填和可选字段数量
  const requiredFieldsCount = required.length;
  const optionalFieldsCount = Object.keys(properties).length - requiredFieldsCount;

  useEffect(() => {
    form.setFieldsValue(initialValues);
    setFormValues(initialValues);
  }, [initialValues, form]);

  return (
    <div className="tool-form">
      {/* 工具信息卡片 */}
      <Card
        size="small"
        style={{ marginBottom: 16 }}
        bodyStyle={{ padding: '12px 16px' }}
      >
        <Row gutter={16} align="middle">
          <Col flex="auto">
            <Space>
              <Title level={5} style={{ margin: 0 }}>
                {tool.name}
              </Title>
              <Badge
                count={`${requiredFieldsCount}项必填`}
                style={{ backgroundColor: '#52c41a' }}
              />
              {optionalFieldsCount > 0 && (
                <Badge
                  count={`${optionalFieldsCount}项可选`}
                  style={{ backgroundColor: '#1890ff' }}
                />
              )}
            </Space>
            <Text type="secondary" style={{ fontSize: '12px' }}>
              {tool.description}
            </Text>
          </Col>
          <Col>
            <Space>
              <Tooltip title={`预计耗时：${tool.estimatedTime}`}>
                <Tag icon={<InfoCircleOutlined />} color="blue">
                  {tool.estimatedTime}
                </Tag>
              </Tooltip>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 验证错误提示 */}
      {validationErrors.length > 0 && (
        <Alert
          type="error"
          message="输入验证失败"
          description={
            <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>
              {validationErrors.map((error, index) => (
                <li key={index}>{error}</li>
              ))}
            </ul>
          }
          style={{ marginBottom: 16 }}
          closable
          onClose={() => setValidationErrors([])}
        />
      )}

      {/* 模板功能 */}
      {savedTemplates.length > 0 && (
        <Card size="small" style={{ marginBottom: 16 }}>
          <Collapse ghost>
            <Panel
              header={
                <Space>
                  <HistoryOutlined />
                  <span>使用已保存的模板</span>
                  <Badge count={savedTemplates.length} />
                </Space>
              }
              key="templates"
            >
              <Row gutter={[8, 8]}>
                {savedTemplates.map(template => (
                  <Col key={template.id}>
                    <Button
                      size="small"
                      onClick={() => handleLoadTemplate(template.id)}
                      disabled={loading}
                    >
                      {template.name}
                    </Button>
                  </Col>
                ))}
              </Row>
            </Panel>
          </Collapse>
        </Card>
      )}

      {/* 主表单 */}
      <Form
        form={form}
        layout="vertical"
        initialValues={initialValues}
        onFinish={handleSubmit}
        onValuesChange={handleValuesChange}
        disabled={disabled}
      >
        {/* 必填字段 */}
        <Card
          title={
            <Space>
              <span>必填信息</span>
              <Badge count={requiredFieldsCount} style={{ backgroundColor: '#52c41a' }} />
            </Space>
          }
          size="small"
          style={{ marginBottom: 16 }}
        >
          <Row gutter={16}>
            {Object.entries(properties)
              .filter(([fieldName]) => required.includes(fieldName))
              .map(([fieldName, fieldSchema]) => renderFormField(fieldName, fieldSchema))}
          </Row>
        </Card>

        {/* 可选字段 */}
        {optionalFieldsCount > 0 && (
          <Card
            title={
              <Space>
                <span>可选信息</span>
                <Badge count={optionalFieldsCount} style={{ backgroundColor: '#1890ff' }} />
                <Switch
                  size="small"
                  checked={showOptionalFields}
                  onChange={setShowOptionalFields}
                  checkedChildren="显示"
                  unCheckedChildren="隐藏"
                />
              </Space>
            }
            size="small"
            style={{ marginBottom: 16 }}
          >
            {showOptionalFields && (
              <Row gutter={16}>
                {Object.entries(properties)
                  .filter(([fieldName]) => !required.includes(fieldName))
                  .map(([fieldName, fieldSchema]) => renderFormField(fieldName, fieldSchema))}
              </Row>
            )}
            {!showOptionalFields && (
              <div style={{ textAlign: 'center', padding: '20px', color: '#8c8c8c' }}>
                <BulbOutlined style={{ fontSize: '24px', marginBottom: '8px' }} />
                <div>点击上方开关显示可选字段</div>
              </div>
            )}
          </Card>
        )}

        {/* 使用说明 */}
        {tool.usageInstructions && tool.usageInstructions.length > 0 && (
          <Card size="small" style={{ marginBottom: 16 }}>
            <Collapse ghost>
              <Panel
                header={
                  <Space>
                    <InfoCircleOutlined />
                    <span>使用说明</span>
                  </Space>
                }
                key="instructions"
              >
                <ol style={{ margin: 0, paddingLeft: '20px' }}>
                  {tool.usageInstructions.map((instruction, index) => (
                    <li key={index} style={{ marginBottom: '4px' }}>
                      {instruction}
                    </li>
                  ))}
                </ol>
              </Panel>
            </Collapse>
          </Card>
        )}

        {/* 操作按钮 */}
        <Card size="small">
          <Row justify="space-between" align="middle">
            <Col>
              <Space>
                <Button
                  icon={<ReloadOutlined />}
                  onClick={handleReset}
                  disabled={loading}
                >
                  重置
                </Button>
                {onSaveTemplate && (
                  <Button
                    icon={<SaveOutlined />}
                    onClick={() => setSaveTemplateModalVisible(true)}
                    disabled={loading || Object.keys(formValues).length === 0}
                  >
                    保存模板
                  </Button>
                )}
              </Space>
            </Col>
            <Col>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                size="large"
              >
                {loading ? '生成中...' : '开始生成'}
              </Button>
            </Col>
          </Row>
        </Card>
      </Form>

      {/* 预览信息 */}
      {showPreview && Object.keys(formValues).length > 0 && (
        <Card
          title={
            <Space>
              <InfoCircleOutlined />
              <span>输入预览</span>
            </Space>
          }
          size="small"
          style={{ marginTop: 16 }}
        >
          <Row gutter={16}>
            {Object.entries(formValues)
              .filter(([_, value]) => value !== undefined && value !== null && value !== '')
              .map(([key, value]) => {
                const fieldSchema = properties[key];
                const displayValue = Array.isArray(value) ? value.join(', ') : String(value);
                
                return (
                  <Col xs={24} sm={12} key={key}>
                    <div style={{ marginBottom: '8px' }}>
                      <Text strong>{fieldSchema?.title || key}：</Text>
                      <Text>{displayValue}</Text>
                    </div>
                  </Col>
                );
              })}
          </Row>
        </Card>
      )}
    </div>
  );
};

export default ToolForm;