import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import { Header } from '@elitekmath/ui';
import Dashboard from './pages/Dashboard';
import Courses from './pages/Courses';
import Assignments from './pages/Assignments';
import Progress from './pages/Progress';
import AIAssistant from './pages/AIAssistant';
import Profile from './pages/Profile';
import useStudentStore from './store/studentStore';

function App() {
  const { user } = useStudentStore();
  const location = useLocation();

  const sidebarItems = [
    { id: 'dashboard', label: '学习仪表板', icon: '📊', path: '/' },
    { id: 'courses', label: '课程学习', icon: '📚', path: '/courses' },
    { id: 'assignments', label: '作业系统', icon: '📝', path: '/assignments' },
    { id: 'progress', label: '进度追踪', icon: '📈', path: '/progress' },
    { id: 'ai', label: 'AI助手', icon: '🤖', path: '/ai-assistant' },
    { id: 'profile', label: '个人中心', icon: '👤', path: '/profile' },
  ];

  const isActive = (path: string) => {
    if (path === '/') {
      return location.pathname === '/';
    }
    return location.pathname.startsWith(path);
  };

  return (
    <div className="min-h-screen bg-[#F8F9FA]">
      <div className="flex">
        {/* 侧边栏 */}
        <div className="w-64 bg-[#0A2540] min-h-screen flex flex-col">
          <div className="p-6 flex items-center gap-3">
            <div className="w-10 h-10 bg-[#FFD700] rounded-lg flex items-center justify-center text-2xl">
              📚
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-tight">EliteKmath</h1>
              <p className="text-xs text-white/50 mt-0.5">学生端</p>
            </div>
          </div>

          <nav className="flex-1 mt-6 px-4 space-y-2">
            {sidebarItems.map((item) => {
              const active = isActive(item.path);
              return (
                <Link
                  key={item.id}
                  to={item.path}
                  className={`
                    w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium
                    transition-all duration-200
                    ${active
                      ? 'bg-[#FFD700] text-[#0A2540] shadow-lg scale-[1.02]'
                      : 'text-white/70 hover:text-white hover:bg-white/10'
                    }
                  `}
                >
                  <span className="text-lg">{item.icon}</span>
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        {/* 主内容区 */}
        <div className="flex-1 flex flex-col">
          <Header
            title="欢迎回来"
            subtitle={user?.name || '同学'}
            user={user}
          />
          
          <main className="flex-1 p-6">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/courses" element={<Courses />} />
              <Route path="/courses/:id" element={<Courses />} />
              <Route path="/assignments" element={<Assignments />} />
              <Route path="/progress" element={<Progress />} />
              <Route path="/ai-assistant" element={<AIAssistant />} />
              <Route path="/profile" element={<Profile />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    </div>
  );
}

export default App;
