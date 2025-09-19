import React, { useState, useEffect } from 'react';
import { 
  Row, 
  Col, 
  Card, 
  Statistic, 
  Typography, 
  Space, 
  Button, 
  Avatar, 
  List, 
  Tag, 
  Progress,
  Calendar,
  Badge,
  Timeline,
  Carousel,
  Tabs,
  Empty,
  Tooltip,
  Divider,
  Alert
} from 'antd';
import { 
  UserOutlined, 
  ToolOutlined, 
  BookOutlined, 
  TrophyOutlined, 
  ClockCircleOutlined, 
  StarOutlined,
  RiseOutlined,
  TeamOutlined,
  CalendarOutlined,
  FireOutlined,
  BellOutlined,
  RightOutlined,
  PlusOutlined,
  LineChartOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons';
import { useAuthStore } from '@/app/store/authStore';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';

const { Title, Text, Paragraph } = Typography;
const { TabPane } = Tabs;

export const Dashboard: React.FC = () => {
  const { user } = useAuthStore();

  // 模拟数据
  const stats = {
    totalTools: 25,
    usageThisMonth: 156,
    completedTasks: 89,
    efficiency: 85,
  };

  const recentActivities = [
    {
      id: 1,
      type: 'tool_usage',
      title: '使用了教案生成器',
      description: '生成了《数学-二元一次方程》教案',
      time: '2分钟前',
      icon: <ToolOutlined className="text-blue-500" />,
    },
    {
      id: 2,
      type: 'completion',
      title: '完成了作业批改',
      description: '批改了30份数学作业',
      time: '1小时前',
      icon: <BookOutlined className="text-green-500" />,
    },
    {
      id: 3,
      type: 'achievement',
      title: '获得效率达人徽章',
      description: '连续7天使用AI工具提升工作效率',
      time: '今天',
      icon: <TrophyOutlined className="text-yellow-500" />,
    },
  ];

  const popularTools = [
    { name: '教案生成器', usage: 45, trend: '+12%' },
    { name: '作业批改助手', usage: 38, trend: '+8%' },
    { name: '试题生成器', usage: 32, trend: '+15%' },
    { name: '学情分析', usage: 28, trend: '+5%' },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* 欢迎区域 */}
      <Card className="bg-gradient-to-r from-blue-50 to-purple-50 border-0">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Avatar size={64} src={user?.avatar} icon={<UserOutlined />} />
            <div>
              <Title level={3} className="mb-1">
                欢迎回来，{user?.profile?.firstName || user?.username}！
              </Title>
              <Text type="secondary">
                今天是美好的一天，让我们一起用AI提升教学效率
              </Text>
            </div>
          </div>
          <Button type="primary" size="large" icon={<ToolOutlined />}>
            开始使用工具
          </Button>
        </div>
      </Card>

      {/* 统计卡片 */}
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="可用工具"
              value={stats.totalTools}
              prefix={<ToolOutlined className="text-blue-500" />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="本月使用"
              value={stats.usageThisMonth}
              prefix={<RiseOutlined className="text-green-500" />}
              suffix="次"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="完成任务"
              value={stats.completedTasks}
              prefix={<TrophyOutlined className="text-orange-500" />}
              suffix="个"
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="效率提升"
              value={stats.efficiency}
              prefix={<TeamOutlined className="text-purple-500" />}
              suffix="%"
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        {/* 最近活动 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <ClockCircleOutlined />
                最近活动
              </Space>
            }
            extra={<Button type="link">查看全部</Button>}
          >
            <List
              itemLayout="horizontal"
              dataSource={recentActivities}
              renderItem={(item) => (
                <List.Item>
                  <List.Item.Meta
                    avatar={item.icon}
                    title={item.title}
                    description={
                      <div>
                        <div>{item.description}</div>
                        <Text type="secondary" className="text-xs">
                          {item.time}
                        </Text>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          </Card>
        </Col>

        {/* 热门工具 */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <StarOutlined />
                热门工具
              </Space>
            }
            extra={<Button type="link">查看全部</Button>}
          >
            <div className="space-y-4">
              {popularTools.map((tool, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <Text strong>{tool.name}</Text>
                      <Tag color="green">{tool.trend}</Tag>
                    </div>
                    <Progress 
                      percent={tool.usage} 
                      size="small" 
                      showInfo={false}
                      strokeColor={{
                        '0%': '#108ee9',
                        '100%': '#87d068',
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </Col>
      </Row>

      {/* 快速操作 */}
      <Card title="快速操作">
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} md={6}>
            <Button 
              type="dashed" 
              size="large" 
              icon={<ToolOutlined />}
              className="w-full h-20 flex flex-col items-center justify-center"
            >
              <div>创建教案</div>
              <Text type="secondary" className="text-xs">AI智能生成</Text>
            </Button>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Button 
              type="dashed" 
              size="large" 
              icon={<BookOutlined />}
              className="w-full h-20 flex flex-col items-center justify-center"
            >
              <div>批改作业</div>
              <Text type="secondary" className="text-xs">智能批阅</Text>
            </Button>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Button 
              type="dashed" 
              size="large" 
              icon={<TrophyOutlined />}
              className="w-full h-20 flex flex-col items-center justify-center"
            >
              <div>生成试题</div>
              <Text type="secondary" className="text-xs">个性化出题</Text>
            </Button>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Button 
              type="dashed" 
              size="large" 
              icon={<TeamOutlined />}
              className="w-full h-20 flex flex-col items-center justify-center"
            >
              <div>学情分析</div>
              <Text type="secondary" className="text-xs">数据洞察</Text>
            </Button>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default Dashboard;