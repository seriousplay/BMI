import { Card, Button, Input, Alert } from '@elitekmath/ui';
import useStudentStore from '../store/studentStore';

const Profile = () => {
  const { user, logout } = useStudentStore();

  const handleLogout = () => {
    if (confirm('确定要退出登录吗？')) {
      logout();
      window.location.href = '/';
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-[#0A2540]">个人中心</h1>
        <p className="text-gray-600 mt-2">管理你的个人信息和账户设置</p>
      </div>

      {/* 个人信息卡片 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="p-6 col-span-2">
          <h2 className="text-xl font-bold text-[#0A2540] mb-6">个人信息</h2>
          
          <form className="space-y-6">
            <div className="flex items-center gap-6 mb-8">
              <div className="w-24 h-24 bg-gradient-to-br from-[#FFD700] to-orange-500 rounded-full flex items-center justify-center text-4xl text-white">
                {user?.name?.charAt(0) || 'S'}
              </div>
              <div>
                <Button variant="secondary" size="sm">
                  更换头像
                </Button>
                <p className="text-xs text-gray-500 mt-1">支持 JPG、PNG 格式，最大 2MB</p>
              </div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                姓名
              </label>
              <Input
                defaultValue={user?.name || ''}
                placeholder="请输入姓名"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                邮箱
              </label>
              <Input
                type="email"
                defaultValue={user?.email || ''}
                placeholder="请输入邮箱"
                disabled
              />
              <p className="text-xs text-gray-500 mt-1">邮箱不可修改</p>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                学校
              </label>
              <Input
                defaultValue="示例中学"
                placeholder="请输入学校名称"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                年级
              </label>
              <Input
                defaultValue="高一"
                placeholder="请选择年级"
              />
            </div>

            <div className="flex gap-3">
              <Button variant="primary" className="flex-1">
                保存修改
              </Button>
              <Button variant="secondary" className="flex-1">
                取消
              </Button>
            </div>
          </form>
        </Card>

        {/* 账户安全 */}
        <Card className="p-6">
          <h2 className="text-xl font-bold text-[#0A2540] mb-6">账户安全</h2>
          
          <div className="space-y-4">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold">密码</span>
                <Button variant="secondary" size="sm">
                  修改密码
                </Button>
              </div>
              <p className="text-sm text-gray-600">
                建议定期修改密码以保护账户安全
              </p>
            </div>

            <div className="pt-4 border-t">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold">手机号</span>
                <Button variant="secondary" size="sm">
                  绑定手机
                </Button>
              </div>
              <p className="text-sm text-gray-600">
                绑定手机后可以使用手机号登录
              </p>
            </div>

            <div className="pt-4 border-t">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold">两步验证</span>
                <Button variant="secondary" size="sm">
                  开启
                </Button>
              </div>
              <p className="text-sm text-gray-600">
                开启两步验证可以提高账户安全性
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* 学习偏好设置 */}
      <Card className="p-6">
        <h2 className="text-xl font-bold text-[#0A2540] mb-6">学习偏好设置</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="font-semibold mb-4">学习目标</h3>
            <div className="space-y-3">
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="radio" name="goal" defaultChecked className="w-4 h-4" />
                <span>每天学习 30 分钟</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="radio" name="goal" className="w-4 h-4" />
                <span>每天学习 1 小时</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="radio" name="goal" className="w-4 h-4" />
                <span>每天学习 2 小时</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="radio" name="goal" className="w-4 h-4" />
                <span>自定义学习计划</span>
              </label>
            </div>
          </div>

          <div>
            <h3 className="font-semibold mb-4">提醒设置</h3>
            <div className="space-y-3">
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="checkbox" defaultChecked className="w-4 h-4" />
                <span>作业提醒</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="checkbox" defaultChecked className="w-4 h-4" />
                <span>学习提醒</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="checkbox" defaultChecked className="w-4 h-4" />
                <span>成就提醒</span>
              </label>
              <label className="flex items-center gap-3 cursor-pointer">
                <input type="checkbox" className="w-4 h-4" />
                <span>周报推送</span>
              </label>
            </div>
          </div>
        </div>

        <div className="mt-6 flex justify-end">
          <Button variant="primary">保存设置</Button>
        </div>
      </Card>

      {/* 账户操作 */}
      <Card className="p-6">
        <h2 className="text-xl font-bold text-[#0A2540] mb-6">账户操作</h2>
        
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-red-50 rounded-lg border border-red-200">
            <div>
              <div className="font-semibold text-red-800">退出登录</div>
              <p className="text-sm text-red-600">退出后需要重新登录才能访问账户</p>
            </div>
            <Button variant="danger" onClick={handleLogout}>
              退出登录
            </Button>
          </div>

          <Alert variant="warning">
            <div className="font-semibold mb-2">账户删除</div>
            <p className="text-sm mb-3">
              删除账户将永久删除所有数据，包括学习记录、作业提交和成就。此操作不可恢复。
            </p>
            <Button variant="danger" size="sm">
              删除账户
            </Button>
          </Alert>
        </div>
      </Card>

      {/* 账户信息 */}
      <Card className="p-6">
        <h2 className="text-xl font-bold text-[#0A2540] mb-4">账户信息</h2>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600">账户ID:</span>
            <span className="font-mono">{user?.id || 'N/A'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">注册日期:</span>
            <span>2024-01-01</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">上次登录:</span>
            <span>2024-01-15 09:30</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">账户类型:</span>
            <span className="bg-green-100 text-green-800 px-2 py-0.5 rounded">
              学生账户
            </span>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default Profile;
