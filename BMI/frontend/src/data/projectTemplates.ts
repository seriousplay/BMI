import type { ProjectTemplate } from '@/types'

export const projectTemplates: ProjectTemplate[] = [
  // STEM项目模板
  {
    id: 'smart-city-design',
    title: '智慧城市设计挑战',
    description: '学生设计未来智慧城市，融合物联网、AI、环保等前沿技术',
    subjects: ['数学', '物理', '信息技术', '地理'],
    grades: [7, 8, 9],
    duration: 8,
    difficulty: 'intermediate',
    category: 'stem',
    tags: ['人工智能', '可持续发展', '创新设计', '团队协作'],
    icon: 'Setting',
    popularity: 95,
    rating: 4.8,
    author: '北冥智学',
    template: {
      drivingQuestion: '如何设计一座既智能又宜居的未来城市？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'knowledge',
          description: '理解智慧城市的核心技术和运作原理',
          curriculumStandards: ['信息技术课程标准'],
          coreCompetencies: ['创新思维', '科学探究'],
          assessmentCriteria: ['能准确描述物联网在城市中的应用'],
          weight: 30,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2', 
          type: 'skill',
          description: '掌握数据分析和建模技能',
          curriculumStandards: ['数学课程标准'],
          coreCompetencies: ['数学建模', '数据分析'],
          assessmentCriteria: ['能使用数学模型分析城市交通流量'],
          weight: 25,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'competency',
          description: '培养解决复杂问题的能力',
          curriculumStandards: ['核心素养框架'],
          coreCompetencies: ['问题解决', '批判性思维'],
          assessmentCriteria: ['能提出创新的城市问题解决方案'],
          weight: 45,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '城市调研与问题发现',
          description: '调研现有城市问题，确定设计重点',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '实地城市调研',
              description: '走访社区，收集城市问题数据',
              type: 'research',
              format: 'group',
              duration: 180,
              resources: [],
              instructions: ['制定调研计划', '实地观察记录', '数据收集整理'],
              deliverables: ['调研报告', '问题清单'],
              assessmentPoints: ['数据准确性', '问题识别能力']
            }
          ],
          duration: 10,
          dependencies: [],
          learningGoals: ['问题识别', '数据收集'],
          milestones: ['完成城市问题清单'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '技术方案设计',
          description: '基于调研结果设计技术解决方案',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '智能系统设计',
              description: '设计城市智能化系统架构',
              type: 'creation',
              format: 'group',
              duration: 240,
              resources: [],
              instructions: ['学习相关技术', '设计系统架构', '制作原型'],
              deliverables: ['技术方案', '系统原型'],
              assessmentPoints: ['技术可行性', '创新性']
            }
          ],
          duration: 14,
          dependencies: ['phase-1'],
          learningGoals: ['技术应用', '系统设计'],
          milestones: ['完成技术方案设计'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '模型制作与测试',
          description: '制作城市模型并进行功能测试',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '城市模型制作',
              description: '制作智慧城市物理或数字模型',
              type: 'creation',
              format: 'group',
              duration: 300,
              resources: [],
              instructions: ['选择建模工具', '制作模型', '功能测试'],
              deliverables: ['城市模型', '测试报告'],
              assessmentPoints: ['模型完整性', '功能实现度']
            }
          ],
          duration: 15,
          dependencies: ['phase-2'],
          learningGoals: ['实践能力', '测试验证'],
          milestones: ['完成模型制作'],
          status: 'not_started'
        },
        {
          id: 'phase-4',
          name: '方案展示与评价',
          description: '展示设计成果并接受评价反馈',
          order: 4,
          activities: [
            {
              id: 'activity-4',
              title: '成果展示',
              description: '向专家和同学展示智慧城市设计',
              type: 'presentation',
              format: 'class',
              duration: 120,
              resources: [],
              instructions: ['准备展示材料', '演讲展示', '回答提问'],
              deliverables: ['展示PPT', '演讲视频'],
              assessmentPoints: ['表达能力', '方案说服力']
            }
          ],
          duration: 5,
          dependencies: ['phase-3'],
          learningGoals: ['表达能力', '反思改进'],
          milestones: ['完成项目展示'],
          status: 'not_started'
        }
      ]
    }
  },

  // 人文社科模板
  {
    id: 'cultural-heritage-preservation',
    title: '文化遗产数字化保护项目',
    description: '运用数字技术记录和传承本地文化遗产',
    subjects: ['历史', '语文', '信息技术', '美术'],
    grades: [6, 7, 8],
    duration: 6,
    difficulty: 'beginner',
    category: 'humanities',
    tags: ['文化传承', '数字技术', '历史研究', '创意表达'],
    icon: 'Reading',
    popularity: 88,
    rating: 4.6,
    author: '北冥智学',
    template: {
      drivingQuestion: '如何用现代技术让古老文化重新焕发生机？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'knowledge',
          description: '深入了解本地文化遗产的历史价值',
          curriculumStandards: ['历史课程标准'],
          coreCompetencies: ['文化理解', '历史思维'],
          assessmentCriteria: ['能准确描述文化遗产的历史背景'],
          weight: 35,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2',
          type: 'skill', 
          description: '掌握数字化记录和编辑技能',
          curriculumStandards: ['信息技术课程标准'],
          coreCompetencies: ['信息技术应用', '媒体素养'],
          assessmentCriteria: ['能熟练使用数字工具记录文化内容'],
          weight: 30,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'attitude',
          description: '培养对传统文化的认同和保护意识',
          curriculumStandards: ['德育课程标准'],
          coreCompetencies: ['文化自信', '社会责任'],
          assessmentCriteria: ['展现出对文化保护的主动性'],
          weight: 35,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '文化遗产调研',
          description: '实地调研本地文化遗产，了解其历史和现状',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '文化遗产实地考察',
              description: '访问当地文化遗产地点，进行实地调研',
              type: 'research',
              format: 'group',
              duration: 240,
              resources: [],
              instructions: ['制定调研计划', '实地考察记录', '采访相关人员'],
              deliverables: ['调研笔记', '照片资料', '采访记录'],
              assessmentPoints: ['调研深度', '资料完整性']
            }
          ],
          duration: 8,
          dependencies: [],
          learningGoals: ['历史理解', '调研技能'],
          milestones: ['完成文化遗产调研'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '数字化记录制作',
          description: '使用数字技术记录和呈现文化遗产',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '数字内容创作',
              description: '制作文化遗产的数字化内容',
              type: 'creation',
              format: 'mixed',
              duration: 360,
              resources: [],
              instructions: ['学习数字工具', '制作多媒体内容', '编辑整合'],
              deliverables: ['数字展览', '纪录片', '互动地图'],
              assessmentPoints: ['技术运用', '内容质量', '创意表达']
            }
          ],
          duration: 15,
          dependencies: ['phase-1'],
          learningGoals: ['数字技能', '创意表达'],
          milestones: ['完成数字化作品'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '传播与分享',
          description: '向公众展示和分享文化保护成果',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '公众展示活动',
              description: '组织公众展示活动，分享文化保护成果',
              type: 'presentation',
              format: 'class',
              duration: 180,
              resources: [],
              instructions: ['策划展示活动', '准备展览材料', '现场讲解'],
              deliverables: ['展览活动', '宣传材料'],
              assessmentPoints: ['活动组织', '讲解能力', '公众反响']
            }
          ],
          duration: 7,
          dependencies: ['phase-2'],
          learningGoals: ['社会参与', '表达沟通'],
          milestones: ['完成公众展示'],
          status: 'not_started'
        }
      ]
    }
  },

  // 跨学科融合模板
  {
    id: 'sustainable-school-design',
    title: '可持续发展校园改造计划',
    description: '结合环境科学、数学、艺术等学科，设计绿色生态校园',
    subjects: ['数学', '科学', '美术', '地理', '化学'],
    grades: [8, 9, 10],
    duration: 10,
    difficulty: 'advanced',
    category: 'interdisciplinary',
    tags: ['可持续发展', '环境保护', '设计思维', '数据分析'],
    icon: 'Grid',
    popularity: 92,
    rating: 4.9,
    author: '北冥智学',
    template: {
      drivingQuestion: '如何将我们的校园改造成一个可持续发展的绿色生态园区？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'knowledge',
          description: '掌握可持续发展和环境科学原理',
          curriculumStandards: ['科学课程标准', '地理课程标准'],
          coreCompetencies: ['科学思维', '环境意识'],
          assessmentCriteria: ['能解释生态系统平衡原理'],
          weight: 25,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2',
          type: 'skill',
          description: '运用数学建模分析环境数据',
          curriculumStandards: ['数学课程标准'],
          coreCompetencies: ['数学建模', '数据分析'],
          assessmentCriteria: ['能建立校园能耗数学模型'],
          weight: 30,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'competency',
          description: '培养设计思维和创新能力',
          curriculumStandards: ['美术课程标准'],
          coreCompetencies: ['创新设计', '美学感知'],
          assessmentCriteria: ['能设计美观实用的环保方案'],
          weight: 45,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '校园环境现状调研',
          description: '全面调研校园环境现状，识别改进空间',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '环境数据收集',
              description: '收集校园环境相关数据',
              type: 'research',
              format: 'group',
              duration: 200,
              resources: [],
              instructions: ['设计调研方案', '测量环境数据', '分析现状问题'],
              deliverables: ['环境数据报告', '问题分析'],
              assessmentPoints: ['数据准确性', '分析深度']
            }
          ],
          duration: 12,
          dependencies: [],
          learningGoals: ['科学调研', '数据分析'],
          milestones: ['完成环境现状评估'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '可持续方案设计',
          description: '设计校园可持续发展改造方案',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '绿色改造设计',
              description: '设计校园绿色改造的具体方案',
              type: 'creation',
              format: 'mixed',
              duration: 400,
              resources: [],
              instructions: ['学习可持续设计原理', '制定改造方案', '绘制设计图'],
              deliverables: ['改造设计方案', '效果图', '成本分析'],
              assessmentPoints: ['方案可行性', '创新性', '美观性']
            }
          ],
          duration: 20,
          dependencies: ['phase-1'],
          learningGoals: ['设计思维', '可持续理念'],
          milestones: ['完成改造方案设计'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '试点实施与监测',
          description: '选择部分方案进行试点实施',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '小规模试点',
              description: '在校园小范围实施改造试点',
              type: 'experiment',
              format: 'group',
              duration: 300,
              resources: [],
              instructions: ['选择试点区域', '实施改造措施', '监测效果数据'],
              deliverables: ['试点实施报告', '效果监测数据'],
              assessmentPoints: ['实施质量', '数据收集', '效果评估']
            }
          ],
          duration: 15,
          dependencies: ['phase-2'],
          learningGoals: ['实践能力', '效果评估'],
          milestones: ['完成试点实施'],
          status: 'not_started'
        },
        {
          id: 'phase-4',
          name: '成果展示与推广',
          description: '展示项目成果并制定推广计划',
          order: 4,
          activities: [
            {
              id: 'activity-4',
              title: '成果汇报展示',
              description: '向学校和社区展示项目成果',
              type: 'presentation',
              format: 'class',
              duration: 150,
              resources: [],
              instructions: ['制作展示材料', '准备汇报演讲', '制定推广计划'],
              deliverables: ['成果展示', '推广方案'],
              assessmentPoints: ['展示效果', '推广可行性']
            }
          ],
          duration: 8,
          dependencies: ['phase-3'],
          learningGoals: ['表达沟通', '影响推广'],
          milestones: ['完成成果展示'],
          status: 'not_started'
        }
      ]
    }
  },

  // 社会实践模板
  {
    id: 'community-food-security',
    title: '社区食品安全调研项目',
    description: '关注社区食品安全问题，提出改善建议',
    subjects: ['生物', '化学', '社会', '数学'],
    grades: [9, 10, 11],
    duration: 7,
    difficulty: 'intermediate',
    category: 'social-science',
    tags: ['食品安全', '社会调研', '公共健康', '数据分析'],
    icon: 'Users',
    popularity: 85,
    rating: 4.5,
    author: '北冥智学',
    template: {
      drivingQuestion: '我们社区的食品安全状况如何？如何保障居民的饮食健康？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'knowledge',
          description: '了解食品安全科学原理和检测方法',
          curriculumStandards: ['生物课程标准', '化学课程标准'],
          coreCompetencies: ['科学探究', '健康意识'],
          assessmentCriteria: ['能识别常见食品安全风险'],
          weight: 30,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2',
          type: 'skill',
          description: '掌握社会调研和数据分析方法',
          curriculumStandards: ['数学课程标准', '社会课程标准'],
          coreCompetencies: ['社会调研', '统计分析'],
          assessmentCriteria: ['能设计有效的调研问卷'],
          weight: 35,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'attitude',
          description: '培养社会责任感和公民意识',
          curriculumStandards: ['德育课程标准'],
          coreCompetencies: ['社会责任', '公民素养'],
          assessmentCriteria: ['表现出对社区问题的关注'],
          weight: 35,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '食品安全知识学习',
          description: '学习食品安全相关科学知识',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '食品安全科学学习',
              description: '学习食品安全的科学原理和检测方法',
              type: 'research',
              format: 'class',
              duration: 180,
              resources: [],
              instructions: ['阅读专业资料', '实验室检测学习', '案例分析'],
              deliverables: ['学习笔记', '知识总结'],
              assessmentPoints: ['知识掌握度', '理解深度']
            }
          ],
          duration: 8,
          dependencies: [],
          learningGoals: ['科学知识', '检测技能'],
          milestones: ['掌握基础知识'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '社区调研实施',
          description: '深入社区进行食品安全现状调研',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '实地调研活动',
              description: '在社区开展食品安全调研',
              type: 'research',
              format: 'group',
              duration: 300,
              resources: [],
              instructions: ['设计调研方案', '实地走访调研', '样本采集检测'],
              deliverables: ['调研数据', '检测结果', '照片记录'],
              assessmentPoints: ['调研质量', '数据可靠性']
            }
          ],
          duration: 15,
          dependencies: ['phase-1'],
          learningGoals: ['调研技能', '实践能力'],
          milestones: ['完成社区调研'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '数据分析与建议制定',
          description: '分析调研数据，制定改善建议',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '数据分析与方案制定',
              description: '分析调研数据并制定改善建议',
              type: 'creation',
              format: 'group',
              duration: 240,
              resources: [],
              instructions: ['统计分析数据', '识别主要问题', '制定改善方案'],
              deliverables: ['数据分析报告', '改善建议方案'],
              assessmentPoints: ['分析准确性', '建议可行性']
            }
          ],
          duration: 10,
          dependencies: ['phase-2'],
          learningGoals: ['数据分析', '方案制定'],
          milestones: ['完成分析报告'],
          status: 'not_started'
        },
        {
          id: 'phase-4',
          name: '成果汇报与推广',
          description: '向社区汇报调研成果，推广改善建议',
          order: 4,
          activities: [
            {
              id: 'activity-4',
              title: '社区汇报会',
              description: '组织社区汇报会，分享调研成果',
              type: 'presentation',
              format: 'mixed',
              duration: 120,
              resources: [],
              instructions: ['准备汇报材料', '组织汇报会', '推广改善建议'],
              deliverables: ['汇报演示', '宣传材料'],
              assessmentPoints: ['汇报效果', '社区反响']
            }
          ],
          duration: 5,
          dependencies: ['phase-3'],
          learningGoals: ['社会参与', '影响力'],
          milestones: ['完成社区汇报'],
          status: 'not_started'
        }
      ]
    }
  },

  // 艺术创作模板
  {
    id: 'digital-art-storytelling',
    title: '数字艺术叙事创作',
    description: '结合传统文化与现代技术，创作数字艺术作品',
    subjects: ['美术', '语文', '音乐', '信息技术'],
    grades: [6, 7, 8, 9],
    duration: 8,
    difficulty: 'beginner',
    category: 'arts',
    tags: ['数字艺术', '创意表达', '传统文化', '多媒体'],
    icon: 'Picture',
    popularity: 90,
    rating: 4.7,
    author: '北冥智学',
    template: {
      drivingQuestion: '如何用数字艺术的方式讲述我们身边的故事？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'skill',
          description: '掌握数字艺术创作技能',
          curriculumStandards: ['美术课程标准', '信息技术课程标准'],
          coreCompetencies: ['艺术表现', '技术应用'],
          assessmentCriteria: ['能熟练使用数字艺术工具'],
          weight: 40,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2',
          type: 'competency',
          description: '提升创意表达和叙事能力',
          curriculumStandards: ['语文课程标准', '美术课程标准'],
          coreCompetencies: ['创意表达', '叙事能力'],
          assessmentCriteria: ['作品具有明确的叙事主线'],
          weight: 35,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'attitude',
          description: '增强文化认同和艺术欣赏能力',
          curriculumStandards: ['美术课程标准'],
          coreCompetencies: ['文化理解', '审美感知'],
          assessmentCriteria: ['作品体现文化元素'],
          weight: 25,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '故事素材收集',
          description: '收集身边有趣的故事和文化素材',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '故事采集活动',
              description: '采集身边的故事和文化素材',
              type: 'research',
              format: 'mixed',
              duration: 200,
              resources: [],
              instructions: ['选定主题方向', '采访收集故事', '整理素材资料'],
              deliverables: ['故事素材库', '采访记录'],
              assessmentPoints: ['素材丰富性', '故事价值']
            }
          ],
          duration: 10,
          dependencies: [],
          learningGoals: ['故事挖掘', '文化理解'],
          milestones: ['完成素材收集'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '数字艺术学习',
          description: '学习数字艺术创作工具和技巧',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '数字工具学习',
              description: '学习数字艺术创作的工具和技巧',
              type: 'creation',
              format: 'individual',
              duration: 240,
              resources: [],
              instructions: ['选择创作工具', '学习基础技巧', '练习创作技能'],
              deliverables: ['技能练习作品', '工具使用总结'],
              assessmentPoints: ['技能掌握度', '创作质量']
            }
          ],
          duration: 12,
          dependencies: ['phase-1'],
          learningGoals: ['技术技能', '工具运用'],
          milestones: ['掌握创作工具'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '作品创作制作',
          description: '创作数字艺术叙事作品',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '数字艺术创作',
              description: '创作完整的数字艺术叙事作品',
              type: 'creation',
              format: 'individual',
              duration: 400,
              resources: [],
              instructions: ['制定创作计划', '逐步创作实现', '完善作品细节'],
              deliverables: ['数字艺术作品', '创作说明'],
              assessmentPoints: ['艺术水准', '叙事效果', '技术运用']
            }
          ],
          duration: 20,
          dependencies: ['phase-2'],
          learningGoals: ['艺术创作', '叙事表达'],
          milestones: ['完成艺术作品'],
          status: 'not_started'
        },
        {
          id: 'phase-4',
          name: '作品展示交流',
          description: '展示作品并进行创作交流',
          order: 4,
          activities: [
            {
              id: 'activity-4',
              title: '作品展览会',
              description: '组织作品展览和创作经验交流',
              type: 'presentation',
              format: 'class',
              duration: 120,
              resources: [],
              instructions: ['布置展览空间', '介绍创作理念', '交流创作心得'],
              deliverables: ['作品展览', '创作分享'],
              assessmentPoints: ['展示效果', '交流质量']
            }
          ],
          duration: 6,
          dependencies: ['phase-3'],
          learningGoals: ['展示分享', '反思总结'],
          milestones: ['完成作品展示'],
          status: 'not_started'
        }
      ]
    }
  },

  // 环境科学模板
  {
    id: 'water-quality-monitoring',
    title: '校园水质监测与改善',
    description: '监测分析校园水质状况，提出改善方案',
    subjects: ['化学', '生物', '地理', '数学'],
    grades: [9, 10, 11],
    duration: 9,
    difficulty: 'intermediate',
    category: 'environmental',
    tags: ['水质监测', '环境保护', '科学实验', '数据分析'],
    icon: 'Search',
    popularity: 82,
    rating: 4.4,
    author: '北冥智学',
    template: {
      drivingQuestion: '我们校园的水质是否安全？如何改善水环境质量？',
      learningObjectives: [
        {
          id: 'obj-1',
          type: 'knowledge',
          description: '掌握水质分析的科学原理和方法',
          curriculumStandards: ['化学课程标准', '生物课程标准'],
          coreCompetencies: ['科学探究', '实验技能'],
          assessmentCriteria: ['能准确进行水质检测实验'],
          weight: 35,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-2',
          type: 'skill',
          description: '学会环境数据的收集和分析',
          curriculumStandards: ['数学课程标准'],
          coreCompetencies: ['数据处理', '统计分析'],
          assessmentCriteria: ['能分析水质数据趋势'],
          weight: 30,
          measurable: true,
          timeBound: true
        },
        {
          id: 'obj-3',
          type: 'attitude',
          description: '增强环境保护意识和责任感',
          curriculumStandards: ['德育课程标准'],
          coreCompetencies: ['环境意识', '社会责任'],
          assessmentCriteria: ['主动参与环保行动'],
          weight: 35,
          measurable: true,
          timeBound: true
        }
      ],
      phases: [
        {
          id: 'phase-1',
          name: '水质检测方法学习',
          description: '学习水质检测的科学方法',
          order: 1,
          activities: [
            {
              id: 'activity-1',
              title: '水质检测技能培训',
              description: '学习各种水质检测的方法和技能',
              type: 'experiment',
              format: 'class',
              duration: 240,
              resources: [],
              instructions: ['学习检测原理', '掌握检测方法', '练习实验操作'],
              deliverables: ['实验报告', '技能测试'],
              assessmentPoints: ['操作规范性', '结果准确性']
            }
          ],
          duration: 10,
          dependencies: [],
          learningGoals: ['实验技能', '科学方法'],
          milestones: ['掌握检测技能'],
          status: 'not_started'
        },
        {
          id: 'phase-2',
          name: '校园水质调查',
          description: '全面调查校园各处水质状况',
          order: 2,
          activities: [
            {
              id: 'activity-2',
              title: '水质监测调查',
              description: '对校园各个水源进行全面检测',
              type: 'experiment',
              format: 'group',
              duration: 300,
              resources: [],
              instructions: ['制定监测计划', '采集水样检测', '记录数据结果'],
              deliverables: ['监测数据', '水质地图'],
              assessmentPoints: ['数据完整性', '检测质量']
            }
          ],
          duration: 18,
          dependencies: ['phase-1'],
          learningGoals: ['实地调研', '数据收集'],
          milestones: ['完成水质调查'],
          status: 'not_started'
        },
        {
          id: 'phase-3',
          name: '数据分析与问题诊断',
          description: '分析监测数据，诊断水质问题',
          order: 3,
          activities: [
            {
              id: 'activity-3',
              title: '数据分析与诊断',
              description: '深入分析水质数据，识别问题根源',
              type: 'creation',
              format: 'group',
              duration: 200,
              resources: [],
              instructions: ['统计分析数据', '对比标准指标', '诊断问题原因'],
              deliverables: ['分析报告', '问题诊断'],
              assessmentPoints: ['分析深度', '问题识别']
            }
          ],
          duration: 8,
          dependencies: ['phase-2'],
          learningGoals: ['数据分析', '问题诊断'],
          milestones: ['完成问题分析'],
          status: 'not_started'
        },
        {
          id: 'phase-4',
          name: '改善方案设计',
          description: '设计水质改善的具体方案',
          order: 4,
          activities: [
            {
              id: 'activity-4',
              title: '改善方案制定',
              description: '制定校园水质改善的实施方案',
              type: 'creation',
              format: 'group',
              duration: 180,
              resources: [],
              instructions: ['研究改善技术', '设计实施方案', '评估可行性'],
              deliverables: ['改善方案', '实施计划'],
              assessmentPoints: ['方案科学性', '可行性']
            }
          ],
          duration: 8,
          dependencies: ['phase-3'],
          learningGoals: ['方案设计', '技术应用'],
          milestones: ['完成改善方案'],
          status: 'not_started'
        },
        {
          id: 'phase-5',
          name: '方案推广与实施',
          description: '推广改善方案并组织实施',
          order: 5,
          activities: [
            {
              id: 'activity-5',
              title: '方案推广实施',
              description: '向学校推广方案并参与实施',
              type: 'presentation',
              format: 'mixed',
              duration: 150,
              resources: [],
              instructions: ['制作推广材料', '汇报改善方案', '参与实施过程'],
              deliverables: ['推广材料', '实施记录'],
              assessmentPoints: ['推广效果', '参与程度']
            }
          ],
          duration: 7,
          dependencies: ['phase-4'],
          learningGoals: ['推广能力', '实践参与'],
          milestones: ['完成方案推广'],
          status: 'not_started'
        }
      ]
    }
  }
]

// 按分类组织模板
export const getTemplatesByCategory = (category: string): ProjectTemplate[] => {
  return projectTemplates.filter(template => template.category === category)
}

// 获取热门模板
export const getPopularTemplates = (limit: number = 5): ProjectTemplate[] => {
  return projectTemplates
    .sort((a, b) => b.popularity - a.popularity)
    .slice(0, limit)
}

// 按难度筛选模板
export const getTemplatesByDifficulty = (difficulty: string): ProjectTemplate[] => {
  return projectTemplates.filter(template => template.difficulty === difficulty)
}

// 按年级筛选模板
export const getTemplatesByGrade = (grade: number): ProjectTemplate[] => {
  return projectTemplates.filter(template => template.grades.includes(grade))
}

// 搜索模板
export const searchTemplates = (query: string): ProjectTemplate[] => {
  const searchLower = query.toLowerCase()
  return projectTemplates.filter(template => 
    template.title.toLowerCase().includes(searchLower) ||
    template.description.toLowerCase().includes(searchLower) ||
    template.tags.some(tag => tag.toLowerCase().includes(searchLower)) ||
    template.subjects.some(subject => subject.toLowerCase().includes(searchLower))
  )
}