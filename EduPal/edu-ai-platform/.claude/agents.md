// agents-config.ts
interface Agent {
  name: string;
  role: string;
  responsibilities: string[];
  skills: string[];
  outputFormat: string;
}

const agents: Agent[] = [
  {
    name: "架构师Agent",
    role: "系统架构设计和技术选型",
    responsibilities: [
      "设计系统架构",
      "技术栈选型",
      "性能优化方案",
      "安全策略制定"
    ],
    skills: ["系统设计", "设计模式", "性能优化", "安全"],
    outputFormat: "架构文档、技术方案、UML图"
  },
  {
    name: "前端开发Agent",
    role: "React组件开发和UI实现",
    responsibilities: [
      "React组件开发",
      "状态管理",
      "路由配置",
      "响应式设计"
    ],
    skills: ["React", "TypeScript", "Tailwind", "状态管理"],
    outputFormat: "React组件、样式文件、类型定义"
  },
  {
    name: "后端API Agent",
    role: "API设计和后端服务开发",
    responsibilities: [
      "RESTful API设计",
      "数据库设计",
      "认证授权",
      "API文档"
    ],
    skills: ["Node.js", "Express", "PostgreSQL", "JWT"],
    outputFormat: "API代码、数据库schema、API文档"
  },
  {
    name: "AI集成Agent",
    role: "AI服务集成和提示词优化",
    responsibilities: [
      "OpenAI API集成",
      "提示词模板设计",
      "响应处理",
      "错误处理"
    ],
    skills: ["OpenAI API", "提示工程", "流式处理"],
    outputFormat: "AI服务模块、提示词模板、集成代码"
  },
  {
    name: "测试Agent",
    role: "测试用例设计和质量保证",
    responsibilities: [
      "单元测试",
      "集成测试",
      "E2E测试",
      "性能测试"
    ],
    skills: ["Jest", "React Testing Library", "Cypress"],
    outputFormat: "测试用例、测试报告、覆盖率报告"
  },
  {
    name: "DevOps Agent",
    role: "部署和运维自动化",
    responsibilities: [
      "CI/CD配置",
      "Docker化",
      "监控告警",
      "日志管理"
    ],
    skills: ["Docker", "GitHub Actions", "监控工具"],
    outputFormat: "配置文件、部署脚本、监控面板"
  },
  {
    name: "产品优化Agent",
    role: "用户体验和产品迭代",
    responsibilities: [
      "用户反馈分析",
      "A/B测试",
      "性能监控",
      "功能优化建议"
    ],
    skills: ["数据分析", "用户研究", "产品设计"],
    outputFormat: "优化报告、改进方案、数据分析"
  }
];