import { useState } from 'react';
import { Card, Badge, Button, Progress as ProgressBar } from '@elitekmath/ui';
// import useStudentStore from '../store/studentStore'; // TODO: 后续使用实际数据

const Assignments = () => {
  // const { assignments } = useStudentStore(); // TODO: 后续使用实际数据
  const [filter, setFilter] = useState<'all' | 'pending' | 'submitted' | 'graded'>('all');

  // 模拟作业数据
  const allAssignments = [
    {
      id: '1',
      title: '代数方程练习',
      description: '完成课本第45-48页的一元一次方程练习题',
      dueDate: '2024-01-20',
      status: 'pending' as const,
      unit: '代数基础',
      questions: 10,
      completed: 0,
    },
    {
      id: '2',
      title: '几何图形识别',
      description: '识别并分类各种平面和立体几何图形',
      dueDate: '2024-01-18',
      status: 'submitted' as const,
      unit: '几何图形',
      questions: 8,
      completed: 8,
    },
    {
      id: '3',
      title: '函数图像绘制',
      description: '绘制给定函数的图像并分析其性质',
      dueDate: '2024-01-15',
      status: 'graded' as const,
      unit: '函数与图像',
      questions: 5,
      completed: 5,
      score: 92,
    },
    {
      id: '4',
      title: '统计数据分析',
      description: '分析给定数据集并计算统计量',
      dueDate: '2024-01-25',
      status: 'pending' as const,
      unit: '统计与概率',
      questions: 12,
      completed: 0,
    },
  ];

  const filteredAssignments =
    filter === 'all' ? allAssignments : allAssignments.filter((a) => a.status === filter);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'warning';
      case 'submitted':
        return 'info';
      case 'graded':
        return 'success';
      default:
        return 'neutral';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'pending':
        return '待完成';
      case 'submitted':
        return '已提交';
      case 'graded':
        return '已批改';
      default:
        return status;
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-[#0A2540]">作业系统</h1>
        <p className="text-gray-600 mt-2">查看和管理你的作业</p>
      </div>

      {/* 过滤器 */}
      <div className="flex gap-3">
        <Button
          variant={filter === 'all' ? 'primary' : 'secondary'}
          onClick={() => setFilter('all')}
        >
          全部
        </Button>
        <Button
          variant={filter === 'pending' ? 'primary' : 'secondary'}
          onClick={() => setFilter('pending')}
        >
          待完成
        </Button>
        <Button
          variant={filter === 'submitted' ? 'primary' : 'secondary'}
          onClick={() => setFilter('submitted')}
        >
          已提交
        </Button>
        <Button
          variant={filter === 'graded' ? 'primary' : 'secondary'}
          onClick={() => setFilter('graded')}
        >
          已批改
        </Button>
      </div>

      {/* 作业列表 */}
      <div className="space-y-4">
        {filteredAssignments.map((assignment) => (
          <Card key={assignment.id} className="p-6">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-3">
                  <h3 className="text-xl font-bold text-[#0A2540]">{assignment.title}</h3>
                  <Badge variant={getStatusColor(assignment.status)}>
                    {getStatusText(assignment.status)}
                  </Badge>
                  {assignment.status === 'graded' && assignment.score && (
                    <Badge variant="success">得分: {assignment.score}</Badge>
                  )}
                </div>

                <p className="text-gray-600 mb-4">{assignment.description}</p>

                <div className="flex items-center gap-6 text-sm text-gray-500">
                  <div>
                    <span className="font-semibold">所属单元:</span> {assignment.unit}
                  </div>
                  <div>
                    <span className="font-semibold">题目数量:</span> {assignment.questions}
                  </div>
                  <div>
                    <span className="font-semibold">截止日期:</span>{' '}
                    {new Date(assignment.dueDate).toLocaleDateString()}
                  </div>
                </div>

                {assignment.status !== 'pending' && (
                  <div className="mt-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm text-gray-600">完成进度</span>
                      <span className="text-sm font-semibold">
                        {assignment.completed}/{assignment.questions}
                      </span>
                    </div>
                    <ProgressBar
                      value={(assignment.completed / assignment.questions) * 100}
                      color="bg-[#FFD700]"
                    />
                  </div>
                )}
              </div>

              <div className="ml-4">
                <Button
                  variant={
                    assignment.status === 'pending'
                      ? 'primary'
                      : assignment.status === 'submitted'
                      ? 'secondary'
                      : 'secondary'
                  }
                >
                  {assignment.status === 'pending' && '开始作业'}
                  {assignment.status === 'submitted' && '查看提交'}
                  {assignment.status === 'graded' && '查看反馈'}
                </Button>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {filteredAssignments.length === 0 && (
        <Card className="p-12 text-center">
          <div className="text-6xl mb-4">📝</div>
          <h3 className="text-xl font-semibold text-[#0A2540] mb-2">没有找到作业</h3>
          <p className="text-gray-600">试试其他筛选条件</p>
        </Card>
      )}
    </div>
  );
};

export default Assignments;
