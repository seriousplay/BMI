import React, { useState, useEffect } from 'react';
import { 
  Form, 
  Input, 
  Button, 
  Card, 
  Typography, 
  Result, 
  Steps, 
  Alert,
  Space,
  Divider,
  Row,
  Col
} from 'antd';
import { 
  MailOutlined, 
  ArrowLeftOutlined, 
  LockOutlined,
  SafetyCertificateOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  EyeInvisibleOutlined,
  EyeTwoTone
} from '@ant-design/icons';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuthStore } from '@/app/store/authStore';

const { Title, Text, Paragraph } = Typography;

export const ForgotPasswordPage: React.FC = () => {
  const [form] = Form.useForm();
  const [resetForm] = Form.useForm();
  const [searchParams] = useSearchParams();
  const [currentStep, setCurrentStep] = useState(0);
  const [emailSent, setEmailSent] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [resetToken] = useState(searchParams.get('token'));
  
  const navigate = useNavigate();
  const { resetPassword, isLoading, error, clearError } = useAuthStore();

  // 清除错误信息
  useEffect(() => {
    return () => {
      clearError();
    };
  }, [clearError]);

  // 倒计时处理
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (countdown > 0) {
      timer = setTimeout(() => setCountdown(countdown - 1), 1000);
    }
    return () => clearTimeout(timer);
  }, [countdown]);

  // 检查是否有重置token
  useEffect(() => {
    if (resetToken) {
      setCurrentStep(2);
    }
  }, [resetToken]);

  // 发送重置邮件
  const onFinish = async (values: { email: string }) => {
    try {
      await resetPassword(values.email);
      setEmailSent(true);
      setCurrentStep(1);
      setCountdown(60);
    } catch (error) {
      // 错误已在store中处理
    }
  };

  // 重置密码
  const onResetPassword = async (values: { password: string; confirmPassword: string }) => {
    try {
      // TODO: 实现重置密码API
      console.log('Reset password with token:', resetToken, values);
      navigate('/auth/login?message=password-reset-success');
    } catch (error) {
      console.error('Reset password failed:', error);
    }
  };

  // 重新发送邮件
  const resendEmail = async () => {
    const email = form.getFieldValue('email');
    if (email) {
      try {
        await resetPassword(email);
        setCountdown(60);
      } catch (error) {
        // 错误已在store中处理
      }
    }
  };

  const steps = [
    {
      title: '输入邮箱',
      description: '输入注册邮箱地址',
      icon: <MailOutlined />,
    },
    {
      title: '验证邮箱',
      description: '查收重置邮件',
      icon: <CheckCircleOutlined />,
    },
    {
      title: '重置密码',
      description: '设置新密码',
      icon: <LockOutlined />,
    },
  ];

  // 步骤1：输入邮箱
  const emailStep = (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <Title level={3} className="mb-2">找回密码</Title>
        <Paragraph className="text-gray-500">
          请输入您的注册邮箱地址，我们将发送重置密码的链接
        </Paragraph>
      </div>

      {error && (
        <Alert
          message="发送失败"
          description={error}
          type="error"
          showIcon
          className="mb-6"
          closable
          onClose={clearError}
        />
      )}

      <Form
        form={form}
        name="forgot-password"
        onFinish={onFinish}
        autoComplete="off"
        layout="vertical"
        size="large"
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
            placeholder="请输入注册时使用的邮箱地址"
            className="h-12"
          />
        </Form.Item>

        <Form.Item className="mb-6">
          <Button
            type="primary"
            htmlType="submit"
            loading={isLoading}
            className="w-full h-12 text-base font-medium"
            size="large"
          >
            发送重置链接
          </Button>
        </Form.Item>
      </Form>

      <Divider />

      <div className="text-center space-y-4">
        <div>
          <Text type="secondary" className="mr-2">记起密码了？</Text>
          <Link to="/auth/login" className="text-blue-600 hover:text-blue-500">
            立即登录
          </Link>
        </div>
        <div>
          <Text type="secondary" className="mr-2">没有账号？</Text>
          <Link to="/auth/register" className="text-blue-600 hover:text-blue-500">
            立即注册
          </Link>
        </div>
      </div>
    </div>
  );

  // 步骤2：验证邮箱
  const verificationStep = (
    <div className="space-y-6">
      <Result
        status="success"
        icon={<div className="text-6xl text-green-500"><MailOutlined /></div>}
        title="邮件已发送"
        subTitle={
          <div className="space-y-4">
            <Paragraph className="text-gray-500">
              我们已向 <strong>{form.getFieldValue('email')}</strong> 发送了重置密码的邮件
            </Paragraph>
            <div className="bg-blue-50 p-4 rounded-lg text-left space-y-2">
              <div className="flex items-center text-blue-600">
                <CheckCircleOutlined className="mr-2" />
                <span className="font-medium">请按照以下步骤操作：</span>
              </div>
              <ul className="text-sm text-gray-600 space-y-1 ml-6">
                <li>1. 查收您的邮箱（包括垃圾邮件文件夹）</li>
                <li>2. 点击邮件中的重置密码链接</li>
                <li>3. 按照页面提示设置新密码</li>
              </ul>
            </div>
          </div>
        }
        extra={[
          <div key="actions" className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/auth/login">
                <Button type="primary" size="large">
                  返回登录
                </Button>
              </Link>
              <Button 
                size="large"
                onClick={resendEmail}
                disabled={countdown > 0}
                icon={<ClockCircleOutlined />}
              >
                {countdown > 0 ? `${countdown}s后重发` : '重新发送邮件'}
              </Button>
            </div>
            <div className="text-center">
              <Button 
                type="link" 
                onClick={() => setCurrentStep(0)}
                icon={<ArrowLeftOutlined />}
              >
                使用其他邮箱
              </Button>
            </div>
          </div>
        ]}
      />
    </div>
  );

  // 步骤3：重置密码
  const resetPasswordStep = (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <Title level={3} className="mb-2">设置新密码</Title>
        <Paragraph className="text-gray-500">
          请为您的账号设置一个新的安全密码
        </Paragraph>
      </div>

      <Form
        form={resetForm}
        name="reset-password"
        onFinish={onResetPassword}
        autoComplete="off"
        layout="vertical"
        size="large"
      >
        <Form.Item
          name="password"
          label="新密码"
          rules={[
            { required: true, message: '请输入新密码' },
            { min: 6, message: '密码至少6位字符' },
            { 
              pattern: /^(?=.*[a-zA-Z])(?=.*\d).+$/, 
              message: '密码需包含字母和数字' 
            },
          ]}
          hasFeedback
        >
          <Input.Password
            prefix={<LockOutlined className="text-gray-400" />}
            placeholder="请输入新密码（至少6位，包含字母和数字）"
            className="h-12"
            iconRender={(visible) => (visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />)}
          />
        </Form.Item>

        <Form.Item
          name="confirmPassword"
          label="确认新密码"
          dependencies={['password']}
          hasFeedback
          rules={[
            { required: true, message: '请确认新密码' },
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (!value || getFieldValue('password') === value) {
                  return Promise.resolve();
                }
                return Promise.reject(new Error('两次输入的密码不一致'));
              },
            }),
          ]}
        >
          <Input.Password
            prefix={<SafetyCertificateOutlined className="text-gray-400" />}
            placeholder="请再次输入新密码"
            className="h-12"
            iconRender={(visible) => (visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />)}
          />
        </Form.Item>

        <Form.Item className="mb-6">
          <Button
            type="primary"
            htmlType="submit"
            loading={isLoading}
            className="w-full h-12 text-base font-medium"
            size="large"
          >
            重置密码
          </Button>
        </Form.Item>
      </Form>

      <Alert
        message="密码安全提示"
        description={
          <ul className="text-sm space-y-1 mt-2">
            <li>• 密码长度至少6位字符</li>
            <li>• 建议包含大小写字母、数字和特殊字符</li>
            <li>• 不要使用容易猜测的个人信息</li>
            <li>• 定期更换密码以保证账户安全</li>
          </ul>
        }
        type="info"
        showIcon
        className="text-left"
      />
    </div>
  );

  const stepComponents = [emailStep, verificationStep, resetPasswordStep];

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 px-4 py-8">
      <div className="w-full max-w-2xl">
        {/* Logo 和标题 */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl mb-4">
            <span className="text-white font-bold text-2xl">E</span>
          </div>
          <Title level={2} className="mb-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            密码重置
          </Title>
          <Paragraph className="text-gray-500 mb-0">
            安全找回您的 EduAI 平台账户密码
          </Paragraph>
        </div>

        <Card className="shadow-xl border-0 rounded-2xl overflow-hidden">
          {/* 步骤指示器 */}
          <div className="mb-8">
            <Steps 
              current={currentStep} 
              items={steps}
              className="px-4"
              size="small"
            />
          </div>

          {/* 步骤内容 */}
          <div className="px-6 pb-6">
            {stepComponents[currentStep]}
          </div>

          {/* 返回链接 */}
          <div className="text-center border-t pt-6 mt-6">
            <Link 
              to="/auth/login" 
              className="inline-flex items-center text-gray-500 hover:text-blue-500 transition-colors"
            >
              <ArrowLeftOutlined className="mr-2" />
              返回登录页面
            </Link>
          </div>
        </Card>

        {/* 帮助信息 */}
        <div className="mt-6 text-center">
          <Alert
            message="需要帮助？"
            description={
              <div className="text-left space-y-1">
                <div>• 如果长时间没有收到邮件，请检查垃圾邮件文件夹</div>
                <div>• 重置链接有效期为24小时，请及时使用</div>
                <div>• 如遇问题，请联系客服: support@eduai.com</div>
              </div>
            }
            type="info"
            showIcon
            className="text-xs"
          />
        </div>
      </div>
    </div>
  );
};