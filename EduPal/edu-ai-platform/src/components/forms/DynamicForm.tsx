import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Form,
  Input,
  InputNumber,
  Select,
  Radio,
  Checkbox,
  Switch,
  DatePicker,
  TimePicker,
  Upload,
  Slider,
  Rate,
  Button,
  Space,
  Divider,
  Card,
  Typography,
  Alert,
  Progress,
} from 'antd';
import {
  UploadOutlined,
  PlusOutlined,
  MinusCircleOutlined,
  InfoCircleOutlined,
} from '@ant-design/icons';
import type { FormInstance, Rule } from 'antd/es/form';
import type { UploadFile } from 'antd/es/upload';

const { TextArea } = Input;
const { RangePicker } = DatePicker;
const { Text, Title } = Typography;

// 表单字段类型定义
export type FieldType =
  | 'input'
  | 'textarea'
  | 'number'
  | 'select'
  | 'multiSelect'
  | 'radio'
  | 'checkbox'
  | 'switch'
  | 'date'
  | 'dateRange'
  | 'time'
  | 'upload'
  | 'slider'
  | 'rate'
  | 'custom'
  | 'group'
  | 'divider'
  | 'text';

// 字段选项
interface FieldOption {
  label: string;
  value: any;
  disabled?: boolean;
  extra?: any;
}

// 表单字段配置
export interface FormField {
  name: string;
  label?: string;
  type: FieldType;
  required?: boolean;
  disabled?: boolean;
  hidden?: boolean;
  
  // 字段属性
  placeholder?: string;
  tooltip?: string;
  help?: string;
  
  // 选项类型字段
  options?: FieldOption[];
  
  // 数值类型字段
  min?: number;
  max?: number;
  step?: number;
  
  // 文本类型字段
  maxLength?: number;
  showCount?: boolean;
  
  // 上传类型字段
  accept?: string;
  maxCount?: number;
  multiple?: boolean;
  
  // 自定义渲染
  render?: (value: any, form: FormInstance) => React.ReactNode;
  
  // 验证规则
  rules?: Rule[];
  
  // 依赖字段
  dependencies?: string[];
  
  // 条件显示
  when?: (values: any) => boolean;
  
  // 默认值
  defaultValue?: any;
  
  // 分组相关
  children?: FormField[];
  
  // 样式
  span?: number;
  className?: string;
  style?: React.CSSProperties;
}

// 表单配置
export interface FormConfig {
  title?: string;
  description?: string;
  layout?: 'horizontal' | 'vertical' | 'inline';
  labelCol?: any;
  wrapperCol?: any;
  size?: 'small' | 'middle' | 'large';
  colon?: boolean;
  requiredMark?: boolean | 'optional';
}

// 动态表单Props
interface DynamicFormProps {
  config: FormConfig;
  fields: FormField[];
  initialValues?: Record<string, any>;
  onValuesChange?: (changedValues: any, allValues: any) => void;
  onFinish?: (values: any) => void | Promise<void>;
  onFinishFailed?: (errorInfo: any) => void;
  form?: FormInstance;
  loading?: boolean;
  submitText?: string;
  resetText?: string;
  showSubmit?: boolean;
  showReset?: boolean;
  submitButtonProps?: any;
  resetButtonProps?: any;
  className?: string;
  style?: React.CSSProperties;
}

const DynamicForm: React.FC<DynamicFormProps> = ({
  config,
  fields,
  initialValues,
  onValuesChange,
  onFinish,
  onFinishFailed,
  form: externalForm,
  loading = false,
  submitText = '提交',
  resetText = '重置',
  showSubmit = true,
  showReset = true,
  submitButtonProps,
  resetButtonProps,
  className,
  style,
}) => {
  const [form] = Form.useForm(externalForm);
  const [fileList, setFileList] = useState<Record<string, UploadFile[]>>({});

  // 监听表单值变化
  const handleValuesChange = useCallback((changedValues: any, allValues: any) => {
    onValuesChange?.(changedValues, allValues);
  }, [onValuesChange]);

  // 处理表单提交
  const handleFinish = useCallback(async (values: any) => {
    try {
      await onFinish?.(values);
    } catch (error) {
      console.error('Form submission error:', error);
    }
  }, [onFinish]);

  // 处理文件上传
  const handleFileChange = useCallback((fieldName: string, { fileList }: any) => {
    setFileList(prev => ({
      ...prev,
      [fieldName]: fileList,
    }));
  }, []);

  // 渲染字段
  const renderField = useCallback((field: FormField, formValues: any): React.ReactNode => {
    // 检查条件显示
    if (field.when && !field.when(formValues)) {
      return null;
    }

    if (field.hidden) {
      return null;
    }

    // 根据字段类型渲染不同的组件
    const getFieldComponent = () => {
      switch (field.type) {
        case 'input':
          return (
            <Input
              placeholder={field.placeholder}
              maxLength={field.maxLength}
              showCount={field.showCount}
              disabled={field.disabled}
            />
          );

        case 'textarea':
          return (
            <TextArea
              placeholder={field.placeholder}
              maxLength={field.maxLength}
              showCount={field.showCount}
              disabled={field.disabled}
              rows={4}
            />
          );

        case 'number':
          return (
            <InputNumber
              placeholder={field.placeholder}
              min={field.min}
              max={field.max}
              step={field.step}
              disabled={field.disabled}
              className="w-full"
            />
          );

        case 'select':
          return (
            <Select
              placeholder={field.placeholder}
              disabled={field.disabled}
              allowClear
            >
              {field.options?.map(option => (
                <Select.Option
                  key={option.value}
                  value={option.value}
                  disabled={option.disabled}
                >
                  {option.label}
                </Select.Option>
              ))}
            </Select>
          );

        case 'multiSelect':
          return (
            <Select
              mode="multiple"
              placeholder={field.placeholder}
              disabled={field.disabled}
              allowClear
            >
              {field.options?.map(option => (
                <Select.Option
                  key={option.value}
                  value={option.value}
                  disabled={option.disabled}
                >
                  {option.label}
                </Select.Option>
              ))}
            </Select>
          );

        case 'radio':
          return (
            <Radio.Group disabled={field.disabled}>
              {field.options?.map(option => (
                <Radio
                  key={option.value}
                  value={option.value}
                  disabled={option.disabled}
                >
                  {option.label}
                </Radio>
              ))}
            </Radio.Group>
          );

        case 'checkbox':
          return (
            <Checkbox.Group disabled={field.disabled}>
              {field.options?.map(option => (
                <Checkbox
                  key={option.value}
                  value={option.value}
                  disabled={option.disabled}
                >
                  {option.label}
                </Checkbox>
              ))}
            </Checkbox.Group>
          );

        case 'switch':
          return (
            <Switch disabled={field.disabled} />
          );

        case 'date':
          return (
            <DatePicker
              placeholder={field.placeholder}
              disabled={field.disabled}
              className="w-full"
            />
          );

        case 'dateRange':
          return (
            <RangePicker
              placeholder={['开始日期', '结束日期']}
              disabled={field.disabled}
              className="w-full"
            />
          );

        case 'time':
          return (
            <TimePicker
              placeholder={field.placeholder}
              disabled={field.disabled}
              className="w-full"
            />
          );

        case 'upload':
          return (
            <Upload
              accept={field.accept}
              multiple={field.multiple}
              maxCount={field.maxCount}
              fileList={fileList[field.name] || []}
              onChange={(info) => handleFileChange(field.name, info)}
              disabled={field.disabled}
            >
              <Button icon={<UploadOutlined />} disabled={field.disabled}>
                选择文件
              </Button>
            </Upload>
          );

        case 'slider':
          return (
            <Slider
              min={field.min}
              max={field.max}
              step={field.step}
              disabled={field.disabled}
            />
          );

        case 'rate':
          return (
            <Rate disabled={field.disabled} />
          );

        case 'custom':
          return field.render?.(form.getFieldValue(field.name), form);

        case 'text':
          return (
            <div className="py-2">
              <Text>{field.label}</Text>
            </div>
          );

        case 'divider':
          return <Divider>{field.label}</Divider>;

        default:
          return null;
      }
    };

    // 处理分组字段
    if (field.type === 'group' && field.children) {
      return (
        <Card
          size="small"
          title={field.label}
          className={field.className}
          style={field.style}
        >
          {field.children.map(childField => (
            <div key={childField.name}>
              {renderField(childField, formValues)}
            </div>
          ))}
        </Card>
      );
    }

    // 非表单项类型直接返回
    if (['text', 'divider'].includes(field.type)) {
      return getFieldComponent();
    }

    // 构建验证规则
    const rules: Rule[] = [...(field.rules || [])];
    if (field.required) {
      rules.unshift({
        required: true,
        message: `请${field.type === 'select' || field.type === 'multiSelect' ? '选择' : '输入'}${field.label}`,
      });
    }

    return (
      <Form.Item
        name={field.name}
        label={field.label}
        rules={rules}
        tooltip={field.tooltip}
        help={field.help}
        dependencies={field.dependencies}
        className={field.className}
        style={field.style}
      >
        {getFieldComponent()}
      </Form.Item>
    );
  }, [form, fileList, handleFileChange]);

  // 获取当前表单值
  const formValues = Form.useWatch([], form);

  // 过滤可见字段
  const visibleFields = useMemo(() => {
    return fields.filter(field => {
      if (field.hidden) return false;
      if (field.when && !field.when(formValues || {})) return false;
      return true;
    });
  }, [fields, formValues]);

  return (
    <div className={className} style={style}>
      {/* 表单头部 */}
      {(config.title || config.description) && (
        <div className="mb-6">
          {config.title && (
            <Title level={3} className="mb-2">
              {config.title}
            </Title>
          )}
          {config.description && (
            <Text type="secondary">{config.description}</Text>
          )}
        </div>
      )}

      {/* 动态表单 */}
      <Form
        form={form}
        layout={config.layout || 'vertical'}
        labelCol={config.labelCol}
        wrapperCol={config.wrapperCol}
        size={config.size}
        colon={config.colon}
        requiredMark={config.requiredMark}
        initialValues={initialValues}
        onValuesChange={handleValuesChange}
        onFinish={handleFinish}
        onFinishFailed={onFinishFailed}
        scrollToFirstError
      >
        {visibleFields.map(field => (
          <div key={field.name}>
            {renderField(field, formValues)}
          </div>
        ))}

        {/* 表单操作按钮 */}
        {(showSubmit || showReset) && (
          <Form.Item className="mb-0 mt-6">
            <Space>
              {showSubmit && (
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  {...submitButtonProps}
                >
                  {submitText}
                </Button>
              )}
              {showReset && (
                <Button
                  onClick={() => form.resetFields()}
                  disabled={loading}
                  {...resetButtonProps}
                >
                  {resetText}
                </Button>
              )}
            </Space>
          </Form.Item>
        )}
      </Form>
    </div>
  );
};

export default DynamicForm;