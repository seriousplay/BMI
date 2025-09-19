import React, { useEffect, useState } from 'react';
import { Row, Col, Card, Typography, Input, Select, Tag, Button, Space, Avatar, Rate, Modal, Form, message } from 'antd';
import { SearchOutlined, FilterOutlined, StarOutlined, PlayCircleOutlined, SendOutlined } from '@ant-design/icons';
import { useToolStore } from '@/app/store/toolStore';
import type { ToolCategory } from '@/app/store/toolStore';

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;
const { TextArea } = Input;

// 简化的工具执行器组件
const SimpleToolExecutor: React.FC<{ tool: any }> = ({ tool }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string>('');

  const handleExecute = async (values: any) => {
    setLoading(true);
    try {
      // 模拟API调用
      const response = await fetch('http://localhost:3003/api/v1/tools/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          toolId: tool.id,
          params: values,
        }),
      });
      
      const data = await response.json();
      console.log('Tool execution response:', data);
      setResult(data.result.output.content);
      message.success('工具执行成功！');
    } catch (error) {
      message.error('工具执行失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <Title level={4}>{tool.name}</Title>
        <Text type="secondary">{tool.description}</Text>
      </div>
      
      <Form form={form} onFinish={handleExecute} layout="vertical">
        {tool.config.requiredFields.includes('subject') && (
          <Form.Item
            name="subject"
            label="学科"
            rules={[{ required: true, message: '请选择学科' }]}
          >
            <Select placeholder="请选择学科">
              <Option value="语文">语文</Option>
              <Option value="数学">数学</Option>
              <Option value="英语">英语</Option>
              <Option value="物理">物理</Option>
              <Option value="化学">化学</Option>
              <Option value="生物">生物</Option>
              <Option value="历史">历史</Option>
              <Option value="地理">地理</Option>
              <Option value="政治">政治</Option>
            </Select>
          </Form.Item>
        )}
        
        {tool.config.requiredFields.includes('grade') && (
          <Form.Item
            name="grade"
            label="年级"
            rules={[{ required: true, message: '请选择年级' }]}
          >
            <Select placeholder="请选择年级">
              <Option value="一年级">一年级</Option>
              <Option value="二年级">二年级</Option>
              <Option value="三年级">三年级</Option>
              <Option value="四年级">四年级</Option>
              <Option value="五年级">五年级</Option>
              <Option value="六年级">六年级</Option>
              <Option value="初一">初一</Option>
              <Option value="初二">初二</Option>
              <Option value="初三">初三</Option>
              <Option value="高一">高一</Option>
              <Option value="高二">高二</Option>
              <Option value="高三">高三</Option>
            </Select>
          </Form.Item>
        )}
        
        {tool.config.requiredFields.includes('topic') && (
          <Form.Item
            name="topic"
            label="课文标题/知识点"
            rules={[{ required: true, message: '请输入课文标题或知识点' }]}
          >
            <Input placeholder="例如：《春天的诗》、分数的基本性质" />
          </Form.Item>
        )}
        
        {tool.config.requiredFields.includes('homework_type') && (
          <Form.Item
            name="homework_type"
            label="作业类型"
            rules={[{ required: true, message: '请选择作业类型' }]}
          >
            <Select placeholder="请选择作业类型">
              <Option value="课后练习">课后练习</Option>
              <Option value="单元测试">单元测试</Option>
              <Option value="期中考试">期中考试</Option>
              <Option value="期末考试">期末考试</Option>
              <Option value="课堂作业">课堂作业</Option>
            </Select>
          </Form.Item>
        )}
        
        {tool.config.requiredFields.includes('communication_type') && (
          <Form.Item
            name="communication_type"
            label="沟通类型"
            rules={[{ required: true, message: '请选择沟通类型' }]}
          >
            <Select placeholder="请选择沟通类型">
              <Option value="表扬信">表扬信</Option>
              <Option value="提醒通知">提醒通知</Option>
              <Option value="问题反馈">问题反馈</Option>
              <Option value="家长会通知">家长会通知</Option>
            </Select>
          </Form.Item>
        )}
        
        {tool.config.requiredFields.includes('student_name') && (
          <Form.Item
            name="student_name"
            label="学生姓名"
            rules={[{ required: true, message: '请输入学生姓名' }]}
          >
            <Input placeholder="请输入学生姓名" />
          </Form.Item>
        )}
        
        <Form.Item>
          <Button 
            type="primary" 
            htmlType="submit" 
            loading={loading}
            icon={<SendOutlined />}
            size="large"
            className="w-full"
          >
            {loading ? '正在生成...' : '开始生成'}
          </Button>
        </Form.Item>
      </Form>
      
      {result && (
        <Card title="生成结果" className="mt-4">
          <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit' }}>
            {result}
          </pre>
        </Card>
      )}
    </div>
  );
};

export const ToolsPage: React.FC = () => {
  const { 
    tools, 
    categories, 
    filters, 
    isLoading, 
    fetchTools, 
    setFilter, 
    getFilteredTools,
    currentTool,
    setCurrentTool 
  } = useToolStore();

  useEffect(() => {
    fetchTools();
  }, [fetchTools]);

  const filteredTools = getFilteredTools();

  return (
    <div className="p-6 space-y-6">
      {/* 页面标题 */}
      <div>
        <Title level={2}>AI工具中心</Title>
        <Text type="secondary">探索强大的AI工具，提升您的教学效率</Text>
      </div>

      {/* 搜索和过滤 */}
      <Card>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={8}>
            <Input
              placeholder="搜索工具..."
              prefix={<SearchOutlined />}
              value={filters.search}
              onChange={(e) => setFilter('search', e.target.value)}
              allowClear
            />
          </Col>
          <Col xs={24} sm={12} md={8}>
            <Select
              placeholder="选择分类"
              value={filters.category}
              onChange={(value) => setFilter('category', value)}
              allowClear
              className="w-full"
            >
              {categories.map(category => (
                <Option key={category.key} value={category.key}>
                  {category.label}
                </Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} sm={12} md={8}>
            <Space>
              <Button icon={<FilterOutlined />}>
                更多筛选
              </Button>
              <Text type="secondary">
                共 {filteredTools.length} 个工具
              </Text>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 工具列表 */}
      <Row gutter={[16, 16]}>
        {filteredTools.map((tool) => (
          <Col key={tool.id} xs={24} sm={12} lg={8} xl={6}>
            <Card
              hoverable
              className="h-full"
              actions={[
                <Button 
                  key="use"
                  type="primary" 
                  icon={<PlayCircleOutlined />}
                  onClick={() => setCurrentTool(tool)}
                >
                  使用工具
                </Button>,
                <Button 
                  key="favorite"
                  icon={<StarOutlined />}
                  type="text"
                >
                  收藏
                </Button>,
              ]}
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between">
                  <Avatar size={48} className="bg-blue-500">
                    {tool.name.charAt(0)}
                  </Avatar>
                  <div className="text-right">
                    <Rate disabled value={tool.rating} className="text-xs" />
                    <div className="text-xs text-gray-500">
                      {tool.usageCount} 次使用
                    </div>
                  </div>
                </div>

                <div>
                  <Title level={5} className="mb-1">
                    {tool.name}
                  </Title>
                  <Text type="secondary" className="text-sm">
                    v{tool.version} · {tool.author}
                  </Text>
                </div>

                <Paragraph 
                  className="text-sm" 
                  ellipsis={{ rows: 2 }}
                >
                  {tool.description}
                </Paragraph>

                <div>
                  <Space size={[0, 4]} wrap>
                    {tool.tags.slice(0, 3).map(tag => (
                      <Tag key={tag} size="small" color="blue">
                        {tag}
                      </Tag>
                    ))}
                    {tool.tags.length > 3 && (
                      <Tag size="small">+{tool.tags.length - 3}</Tag>
                    )}
                  </Space>
                </div>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      {filteredTools.length === 0 && !isLoading && (
        <Card>
          <div className="text-center py-12">
            <Text type="secondary">没有找到匹配的工具</Text>
          </div>
        </Card>
      )}

      {/* 工具执行器 */}
      {currentTool && (
        <Modal
          title={`使用工具: ${currentTool.name}`}
          open={!!currentTool}
          onCancel={() => setCurrentTool(null)}
          footer={null}
          width={800}
          destroyOnHidden
        >
          <SimpleToolExecutor tool={currentTool} />
        </Modal>
      )}
    </div>
  );
};

export default ToolsPage;