import React, { useState, useEffect } from 'react';
import { 
  Form, 
  Input, 
  Button, 
  Checkbox, 
  Card, 
  Typography, 
  Divider, 
  Space,
  Alert,
  Row,
  Col,
  Tabs
} from 'antd';
import { 
  LockOutlined, 
  MailOutlined, 
  GoogleOutlined, 
  WechatOutlined,
  EyeInvisibleOutlined,
  EyeTwoTone,
  SafetyCertificateOutlined,
  MobileOutlined
} from '@ant-design/icons';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuthStore } from '@/app/store/authStore';
import type { LoginCredentials } from '@/app/store/authStore';

const { Title, Text, Paragraph } = Typography;

export const LoginPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loginType, setLoginType] = useState<'email' | 'mobile'>('email');
  const [countdown, setCountdown] = useState(0);
  const navigate = useNavigate();
  const location = useLocation();
  const { login, isLoading, error, clearError } = useAuthStore();

  // 获取重定向路径
  const from = (location.state as any)?.from?.pathname || '/dashboard';

  // 验证码倒计时
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (countdown > 0) {
      timer = setTimeout(() => setCountdown(countdown - 1), 1000);
    }
    return () => clearTimeout(timer);
  }, [countdown]);

  // 清除错误信息
  useEffect(() => {
    return () => {
      clearError();
    };
  }, [clearError]);

  const onFinish = async (values: LoginCredentials & { mobile?: string; captcha?: string }) => {
    try {
      if (loginType === 'email') {
        await login({
          email: values.email,
          password: values.password,
          remember: values.remember,
        });
      } else {
        // 手机号登录逻辑
        await login({
          email: values.mobile!, // 临时使用 mobile 作为 email
          password: values.captcha!,
          remember: values.remember,
        });
      }
      navigate(from, { replace: true });
    } catch (error) {
      // 错误已在store中处理
      console.error('Login failed:', error);
    }
  };

  // 发送验证码
  const sendCaptcha = async () => {
    try {
      const mobile = form.getFieldValue('mobile');
      if (!mobile) {
        form.validateFields(['mobile']);
        return;
      }
      // 模拟发送验证码
      setCountdown(60);
      // TODO: 调用发送验证码API
    } catch (error) {
      console.error('Send captcha failed:', error);
    }
  };

  // 第三方登录
  const handleThirdPartyLogin = async (provider: 'google' | 'wechat') => {
    try {
      // TODO: 实现第三方登录
      console.log(`Login with ${provider}`);
    } catch (error) {
      console.error(`${provider} login failed:`, error);
    }
  };

  // 邮箱登录表单
  const emailLoginForm = (
    <Form
      form={form}
      name="email-login"
      onFinish={onFinish}
      autoComplete="off"
      layout="vertical"
      size="large"
      className="space-y-2"
    >
      <Form.Item
        name="email"
        label="邮箱地址"
        rules={[
          { required: true, message: '请输入邮箱地址' },
          { type: 'email', message: '请输入有效的邮箱地址' },
        ]}
      >
        <Input 
          prefix={<MailOutlined className="text-gray-400" />} 
          placeholder="请输入您的邮箱地址"
          className="h-12"
        />
      </Form.Item>

      <Form.Item
        name="password"
        label="登录密码"
        rules={[
          { required: true, message: '请输入登录密码' },
          { min: 6, message: '密码至少6位字符' },
        ]}
      >
        <Input.Password
          prefix={<LockOutlined className="text-gray-400" />}
          placeholder="请输入您的登录密码"
          className="h-12"
          iconRender={(visible) => (visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />)}
        />
      </Form.Item>

      <Form.Item className="mb-2">
        <Row justify="space-between" align="middle">
          <Col>
            <Form.Item name="remember" valuePropName="checked" noStyle>
              <Checkbox className="text-gray-600">记住登录状态</Checkbox>
            </Form.Item>
          </Col>
          <Col>
            <Link 
              to="/auth/forgot-password" 
              className="text-blue-600 hover:text-blue-500 text-sm"
            >
              忘记密码？
            </Link>
          </Col>
        </Row>
      </Form.Item>

      <Form.Item className="mb-6">
        <Button
          type="primary"
          htmlType="submit"
          loading={isLoading}
          className="w-full h-12 text-base font-medium"
          size="large"
        >
          立即登录
        </Button>
      </Form.Item>
    </Form>
  );

  // 手机号登录表单
  const mobileLoginForm = (
    <Form
      form={form}
      name="mobile-login"
      onFinish={onFinish}
      autoComplete="off"
      layout="vertical"
      size="large"
      className="space-y-2"
    >
      <Form.Item
        name="mobile"
        label="手机号码"
        rules={[
          { required: true, message: '请输入手机号码' },
          { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的手机号码' },
        ]}
      >
        <Input 
          prefix={<MobileOutlined className="text-gray-400" />} 
          placeholder="请输入您的手机号码"
          className="h-12"
        />
      </Form.Item>

      <Form.Item
        name="captcha"
        label="验证码"
        rules={[
          { required: true, message: '请输入验证码' },
          { len: 6, message: '验证码为6位数字' },
        ]}
      >
        <Row gutter={8}>
          <Col flex={1}>
            <Input
              prefix={<SafetyCertificateOutlined className="text-gray-400" />}
              placeholder="请输入6位验证码"
              className="h-12"
            />
          </Col>
          <Col>
            <Button
              onClick={sendCaptcha}
              disabled={countdown > 0}
              className="h-12 px-4"
            >
              {countdown > 0 ? `${countdown}s后重发` : '获取验证码'}
            </Button>
          </Col>
        </Row>
      </Form.Item>

      <Form.Item className="mb-2">
        <Form.Item name="remember" valuePropName="checked" noStyle>
          <Checkbox className="text-gray-600">记住登录状态</Checkbox>
        </Form.Item>
      </Form.Item>

      <Form.Item className="mb-6">
        <Button
          type="primary"
          htmlType="submit"
          loading={isLoading}
          className="w-full h-12 text-base font-medium"
          size="large"
        >
          立即登录
        </Button>
      </Form.Item>
    </Form>
  );

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 px-4">
      <div className="w-full max-w-lg">
        {/* Logo 和标题 */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl mb-4">
            <span className="text-white font-bold text-2xl">E</span>
          </div>
          <Title level={2} className="mb-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            欢迎回来
          </Title>
          <Paragraph className="text-gray-500 mb-0">
            登录 EduAI 智能教育平台，开启高效学习之旅
          </Paragraph>
        </div>

        <Card className="shadow-xl border-0 rounded-2xl overflow-hidden">
          {/* 错误提示 */}
          {error && (
            <Alert
              message="登录失败"
              description={error}
              type="error"
              showIcon
              className="mb-6"
              closable
              onClose={clearError}
            />
          )}

          {/* 登录方式标签页 */}
          <Tabs
            activeKey={loginType}
            onChange={(key) => setLoginType(key as 'email' | 'mobile')}
            centered
            className="mb-4"
            items={[
              {
                key: 'email',
                label: '邮箱登录',
                children: emailLoginForm,
              },
              {
                key: 'mobile',
                label: '手机登录',
                children: mobileLoginForm,
              },
            ]}
          />

          {/* 第三方登录 */}
          <Divider className="my-6">
            <Text type="secondary" className="text-sm px-4">
              其他登录方式
            </Text>
          </Divider>

          <div className="flex justify-center space-x-6 mb-6">
            <Button
              icon={<GoogleOutlined />}
              onClick={() => handleThirdPartyLogin('google')}
              className="flex-1 h-12 border-gray-200 hover:border-blue-400 hover:text-blue-500"
            >
              Google
            </Button>
            <Button
              icon={<WechatOutlined />}
              onClick={() => handleThirdPartyLogin('wechat')}
              className="flex-1 h-12 border-gray-200 hover:border-green-400 hover:text-green-500"
            >
              微信
            </Button>
          </div>

          {/* 注册链接 */}
          <div className="text-center border-t pt-6 mt-6">
            <Text type="secondary" className="mr-2">还没有账号？</Text>
            <Link to="/auth/register" className="text-blue-600 hover:text-blue-500 font-medium">
              立即注册
            </Link>
          </div>
        </Card>

        {/* 测试账号信息 */}
        <div className="mt-6 text-center">
          <Alert
            message="测试账号"
            description={
              <div className="space-y-1 text-left">
                <div>管理员: admin@eduai.com / admin123</div>
                <div>教师: teacher@eduai.com / teacher123</div>
                <div>学生: student@eduai.com / student123</div>
              </div>
            }
            type="info"
            showIcon
            className="text-xs"
          />
        </div>

        {/* 安全提示 */}
        <div className="mt-4 text-center">
          <Text type="secondary" className="text-xs">
            登录即表示您同意我们的
            <Link to="/terms" className="text-blue-600 hover:text-blue-500 mx-1">服务条款</Link>
            和
            <Link to="/privacy" className="text-blue-600 hover:text-blue-500 mx-1">隐私政策</Link>
          </Text>
        </div>
      </div>
    </div>
  );
};