<template>
  <div class="project-based-learning">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-content">
        <h2 class="page-title">项目制学习中心</h2>
        <p class="page-subtitle">设计、实施、追踪跨学科项目制学习的完整平台</p>
      </div>
    </div>

    <!-- PBL概览仪表板 -->
    <div class="pbl-overview">
      <el-row :gutter="24" class="overview-cards">
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="overview-card active-projects">
            <div class="card-content">
              <div class="card-icon">
                <el-icon><Aim /></el-icon>
              </div>
              <div class="card-info">
                <div class="card-value">{{ pblStats.activeProjects }}</div>
                <div class="card-label">活跃项目</div>
                <div class="card-trend">+{{ pblStats.newThisWeek }}本周新增</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="overview-card student-engagement">
            <div class="card-content">
              <div class="card-icon">
                <el-icon><TrendCharts /></el-icon>
              </div>
              <div class="card-info">
                <div class="card-value">{{ pblStats.avgEngagement }}%</div>
                <div class="card-label">平均参与度</div>
                <div class="card-trend">{{ pblStats.engagementTrend }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="overview-card learning-outcomes">
            <div class="card-content">
              <div class="card-icon">
                <el-icon><Trophy /></el-icon>
              </div>
              <div class="card-info">
                <div class="card-value">{{ pblStats.learningOutcomes }}%</div>
                <div class="card-label">目标达成率</div>
                <div class="card-trend">{{ pblStats.outcomesTrend }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="12" :sm="6" :md="6" :lg="6">
          <el-card class="overview-card ai-insights">
            <div class="card-content">
              <div class="card-icon">
                <el-icon><MagicStick /></el-icon>
              </div>
              <div class="card-info">
                <div class="card-value">{{ pblStats.pendingInsights }}</div>
                <div class="card-label">AI洞察</div>
                <div class="card-trend">{{ pblStats.insightsTrend }}</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 智能设计区域 - 独立模块 -->
    <div class="design-section" v-if="!showWizard">
      <el-card class="design-card">
        <div class="design-header">
          <div class="design-title">
            <el-icon class="design-icon"><MagicStick /></el-icon>
            <h3>🧠 AI智能项目设计</h3>
          </div>
          <p class="design-subtitle">让AI帮助您设计符合教育理念的跨学科项目</p>
        </div>
        
        <div class="design-features">
          <el-row :gutter="16">
            <el-col :span="8">
              <div class="feature-item">
                <el-icon class="feature-icon"><Reading /></el-icon>
                <h4>智能情境设计</h4>
                <p>基于真实场景自动生成驱动性问题</p>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="feature-item">
                <el-icon class="feature-icon"><TrendCharts /></el-icon>
                <h4>学科整合建议</h4>
                <p>AI推荐最佳的跨学科连接方案</p>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="feature-item">
                <el-icon class="feature-icon"><DocumentChecked /></el-icon>
                <h4>评估方案生成</h4>
                <p>自动配置多维度项目评估体系</p>
              </div>
            </el-col>
          </el-row>
        </div>
        
        <div class="design-actions">
          <el-button type="primary" @click="startProjectWizard" size="large" class="start-design-btn">
            <el-icon><MagicStick /></el-icon>
            开始AI智能设计
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 智能设计向导 - 全屏模式 -->
    <div class="wizard-fullscreen" v-if="showWizard">
      <div class="wizard-header">
        <h2>🚀 AI智能项目设计向导</h2>
        <el-button @click="exitWizard" type="text" class="exit-btn">
          <el-icon><ArrowLeft /></el-icon>
          返回项目中心
        </el-button>
      </div>
      <ProjectWizard @complete="handleWizardComplete" @cancel="exitWizard" />
    </div>

    <!-- 主要内容区域 - 项目管理 -->
    <div class="main-content" v-if="!showWizard">
      <el-tabs v-model="activeTab" class="pbl-tabs" @tab-change="handleTabChange">
        <!-- 项目概览 -->
        <el-tab-pane name="overview">
          <template #label>
            <span class="tab-label">
              <el-icon><Monitor /></el-icon>
              项目概览
            </span>
          </template>
          <div class="overview-section">
            <!-- 快速行动区域 -->
            <div class="quick-actions">
              <el-row :gutter="16">
                <el-col :span="8">
                  <el-card class="action-card" shadow="hover" @click="startProjectWizard">
                    <div class="action-content">
                      <el-icon class="action-icon"><MagicStick /></el-icon>
                      <h3>创建新项目</h3>
                      <p>使用AI助手设计跨学科项目</p>
                    </div>
                  </el-card>
                </el-col>
                <el-col :span="8">
                  <el-card class="action-card" shadow="hover" @click="openProgressCenter">
                    <div class="action-content">
                      <el-icon class="action-icon"><TrendCharts /></el-icon>
                      <h3>进度中心</h3>
                      <p>监控所有项目的实时进展</p>
                    </div>
                  </el-card>
                </el-col>
                <el-col :span="8">
                  <el-card class="action-card" shadow="hover" @click="openAssessmentCenter">
                    <div class="action-content">
                      <el-icon class="action-icon"><DocumentChecked /></el-icon>
                      <h3>评估中心</h3>
                      <p>设计和管理多维度评估</p>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
            </div>
            
            <!-- 项目健康监控 -->
            <div class="health-monitor">
              <h3 class="section-title">项目健康监控</h3>
              <el-row :gutter="16">
                <el-col :span="12">
                  <el-card>
                    <template #header>
                      <span>需要关注的项目</span>
                    </template>
                    <div class="alert-list">
                      <div 
                        v-for="alert in healthAlerts" 
                        :key="alert.id"
                        class="alert-item"
                        :class="alert.severity"
                      >
                        <el-icon><Warning /></el-icon>
                        <div class="alert-content">
                          <div class="alert-title">{{ alert.title }}</div>
                          <div class="alert-description">{{ alert.description }}</div>
                        </div>
                        <el-button size="small" @click="handleAlert(alert)">处理</el-button>
                      </div>
                    </div>
                  </el-card>
                </el-col>
                <el-col :span="12">
                  <el-card>
                    <template #header>
                      <span>AI洞察与建议</span>
                    </template>
                    <div class="insights-list">
                      <div 
                        v-for="insight in aiInsights" 
                        :key="insight.id"
                        class="insight-item"
                      >
                        <el-icon><MagicStick /></el-icon>
                        <div class="insight-content">
                          <div class="insight-title">{{ insight.title }}</div>
                          <div class="insight-description">{{ insight.description }}</div>
                          <div class="insight-confidence">置信度: {{ insight.confidence }}%</div>
                        </div>
                        <el-button size="small" type="primary" @click="applyInsight(insight)">应用</el-button>
                      </div>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
            </div>

            <!-- 最近项目活动 -->
            <div class="recent-activity">
              <h3 class="section-title">最近项目活动</h3>
              <el-timeline>
                <el-timeline-item 
                  v-for="activity in recentActivities" 
                  :key="activity.id"
                  :timestamp="activity.timestamp"
                  :type="activity.type"
                >
                  <div class="activity-content">
                    <h4>{{ activity.title }}</h4>
                    <p>{{ activity.description }}</p>
                    <el-tag size="small">{{ activity.projectName }}</el-tag>
                  </div>
                </el-timeline-item>
              </el-timeline>
            </div>
          </div>
        </el-tab-pane>


        <!-- 进度追踪 -->
        <el-tab-pane name="progress">
          <template #label>
            <span class="tab-label">
              <el-icon><TrendCharts /></el-icon>
              进度追踪
            </span>
          </template>
          <div class="team-section">
            <el-row :gutter="24">
              <!-- 协作教师列表 -->
              <el-col :span="16">
                <el-card title="协作教师" class="team-card">
                  <template #header>
                    <div class="card-header">
                      <span>协作教师</span>
                      <el-button type="text" @click="inviteTeacher">
                        <el-icon><Plus /></el-icon>
                        邀请教师
                      </el-button>
                    </div>
                  </template>
                  
                  <div class="teacher-list">
                    <div 
                      v-for="teacher in collaboratingTeachers" 
                      :key="teacher.id"
                      class="teacher-item"
                    >
                      <el-avatar :src="teacher.avatar">{{ teacher.name.charAt(0) }}</el-avatar>
                      <div class="teacher-info">
                        <div class="teacher-name">{{ teacher.name }}</div>
                        <div class="teacher-subject">{{ teacher.subject }} • {{ teacher.grade }}</div>
                        <div class="teacher-status">
                          <el-tag 
                            :type="teacher.online ? 'success' : 'info'"
                            size="small"
                          >
                            {{ teacher.online ? '在线' : '离线' }}
                          </el-tag>
                        </div>
                      </div>
                      <div class="teacher-actions">
                        <el-button type="text" @click="startChat(teacher)">
                          <el-icon><ChatDotRound /></el-icon>
                        </el-button>
                        <el-button type="text" @click="viewTeacherProfile(teacher)">
                          <el-icon><View /></el-icon>
                        </el-button>
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>

              <!-- 快速协作工具 -->
              <el-col :span="8">
                <el-card title="快速协作" class="tools-card">
                  <div class="collaboration-tools">
                    <div class="tool-item" @click="createMeeting">
                      <el-icon><VideoCamera /></el-icon>
                      <span>发起会议</span>
                    </div>
                    <div class="tool-item" @click="shareResource">
                      <el-icon><Share /></el-icon>
                      <span>共享资源</span>
                    </div>
                    <div class="tool-item" @click="createDiscussion">
                      <el-icon><ChatSquare /></el-icon>
                      <span>讨论话题</span>
                    </div>
                    <div class="tool-item" @click="scheduleEvent">
                      <el-icon><Calendar /></el-icon>
                      <span>安排活动</span>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>

        <!-- 项目管理 -->
        <el-tab-pane name="projects">
          <template #label>
            <span class="tab-label">
              <el-icon><DocumentCopy /></el-icon>
              项目管理
            </span>
          </template>
          <div class="projects-section">
            <div class="section-header">
              <h3>我的项目</h3>
              <el-button type="primary" @click="startProjectWizard">
                <el-icon><Plus /></el-icon>
                创建新项目
              </el-button>
            </div>
            
            <div v-if="loadingProjects" class="loading-container">
              <el-skeleton :rows="3" animated />
            </div>
            
            <div v-else-if="userProjects.length === 0" class="empty-projects">
              <el-empty description="还没有项目">
                <template #image>
                  <div class="empty-icon">
                    <el-icon size="64"><DocumentCopy /></el-icon>
                  </div>
                </template>
                <div class="empty-content">
                  <h3>欢迎来到项目制学习中心！</h3>
                  <p>通过AI智能设计，创建引人入胜的跨学科学习项目</p>
                </div>
                <div class="empty-actions">
                  <el-button type="primary" @click="startProjectWizard" size="large">
                    <el-icon><Plus /></el-icon>
                    创建我的第一个项目
                  </el-button>
                </div>
              </el-empty>
            </div>
            
            <div v-else class="projects-grid">
              <el-card 
                v-for="project in userProjects" 
                :key="project.id" 
                class="project-card"
                shadow="hover"
              >
                <template #header>
                  <div class="project-header">
                    <h4>{{ project.title }}</h4>
                    <el-tag :type="getProjectStatusType(project.status)">
                      {{ getProjectStatusText(project.status) }}
                    </el-tag>
                  </div>
                </template>
                
                <div class="project-content">
                  <p class="project-description">
                    {{ project.description || '暂无描述' }}
                  </p>
                  
                  <div class="project-highlights" v-if="project.drivingQuestion">
                    <div class="highlight-item">
                      <el-icon><QuestionFilled /></el-icon>
                      <span class="highlight-text">{{ project.drivingQuestion }}</span>
                    </div>
                  </div>
                  
                  <div class="project-meta">
                    <div class="meta-item">
                      <el-icon><User /></el-icon>
                      <span>年级: {{ getGradesDisplay(project.targetGrades) }}</span>
                    </div>
                    <div class="meta-item">
                      <el-icon><Calendar /></el-icon>
                      <span>创建: {{ formatDate(project.createdAt) }}</span>
                    </div>
                  </div>
                  
                  <div class="project-subjects">
                    <el-tag 
                      v-for="subject in getSubjectsDisplay(project.subjectIntegration)" 
                      :key="subject"
                      size="small"
                      type="info"
                    >
                      {{ subject }}
                    </el-tag>
                    <el-tag 
                      v-if="getSubjectsCount(project.subjectIntegration) > 3"
                      size="small"
                      type="info"
                    >
                      +{{ getSubjectsCount(project.subjectIntegration) - 3 }}
                    </el-tag>
                  </div>
                </div>
                
                <template #footer>
                  <div class="project-actions">
                    <el-button 
                      type="primary" 
                      size="small" 
                      @click="viewProject(project)"
                      class="action-btn"
                    >
                      <el-icon><View /></el-icon>
                      查看详情
                    </el-button>
                    <el-button 
                      size="small" 
                      @click="editProject(project)"
                      class="action-btn"
                    >
                      <el-icon><EditPen /></el-icon>
                      编辑
                    </el-button>
                    <el-button 
                      type="danger" 
                      size="small" 
                      @click="deleteProject(project)"
                      class="action-btn delete-btn"
                      plain
                    >
                      <el-icon><Delete /></el-icon>
                      删除
                    </el-button>
                  </div>
                </template>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- 沟通中心 -->
        <el-tab-pane label="沟通中心" name="communication">
          <div class="communication-section">
            <el-row :gutter="24">
              <!-- 消息列表 -->
              <el-col :span="16">
                <el-card class="messages-card">
                  <template #header>
                    <div class="card-header">
                      <span>最近消息</span>
                      <div class="header-actions">
                        <el-badge :value="5" class="message-badge">
                          <el-button type="text">
                            <el-icon><Message /></el-icon>
                          </el-button>
                        </el-badge>
                      </div>
                    </div>
                  </template>

                  <div class="message-list">
                    <div 
                      v-for="message in recentMessages" 
                      :key="message.id"
                      class="message-item"
                      :class="{ 'unread': !message.read }"
                    >
                      <el-avatar :src="message.sender.avatar" size="small">
                        {{ message.sender.name.charAt(0) }}
                      </el-avatar>
                      <div class="message-content">
                        <div class="message-header">
                          <span class="sender-name">{{ message.sender.name }}</span>
                          <span class="message-time">{{ formatTime(message.time) }}</span>
                        </div>
                        <div class="message-text">{{ message.content }}</div>
                        <div class="message-meta">
                          <el-tag size="small" type="info">{{ message.type }}</el-tag>
                        </div>
                      </div>
                    </div>
                  </div>
                </el-card>
              </el-col>

              <!-- 通知公告 -->
              <el-col :span="8">
                <el-card title="通知公告" class="announcements-card">
                  <div class="announcement-list">
                    <div 
                      v-for="announcement in announcements" 
                      :key="announcement.id"
                      class="announcement-item"
                    >
                      <div class="announcement-header">
                        <el-icon class="announcement-icon"><Bell /></el-icon>
                        <span class="announcement-title">{{ announcement.title }}</span>
                      </div>
                      <div class="announcement-content">{{ announcement.content }}</div>
                      <div class="announcement-time">{{ formatTime(announcement.time) }}</div>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>

        <!-- 日程管理 -->
        <el-tab-pane label="日程管理" name="schedule">
          <div class="schedule-section">
            <el-row :gutter="24">
              <!-- 日历视图 -->
              <el-col :span="16">
                <el-card title="协作日程" class="calendar-card">
                  <el-calendar v-model="selectedDate">
                    <template #dateCell="{ data }">
                      <div class="calendar-cell">
                        <div class="date-number">{{ data.day.split('-')[2] }}</div>
                        <div class="date-events">
                          <div 
                            v-for="event in getEventsForDate(data.date)" 
                            :key="event.id"
                            class="event-dot"
                            :class="event.type"
                          ></div>
                        </div>
                      </div>
                    </template>
                  </el-calendar>
                </el-card>
              </el-col>

              <!-- 任务列表 -->
              <el-col :span="8">
                <el-card title="今日任务" class="tasks-card">
                  <div class="task-list">
                    <div 
                      v-for="task in todayTasks" 
                      :key="task.id"
                      class="task-item"
                    >
                      <el-checkbox 
                        v-model="task.completed"
                        @change="updateTaskStatus(task)"
                      />
                      <div class="task-content">
                        <div class="task-title">{{ task.title }}</div>
                        <div class="task-meta">
                          <span class="task-time">{{ task.time }}</span>
                          <el-tag size="small" :type="getTaskPriorityType(task.priority)">
                            {{ task.priority }}
                          </el-tag>
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <el-button type="primary" class="add-task-btn" @click="addTask">
                    <el-icon><Plus /></el-icon>
                    添加任务
                  </el-button>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 创建项目弹窗 -->
    <el-dialog v-model="showCreateProject" title="创建跨学科项目" width="600px">
      <el-form :model="newProject" label-width="100px">
        <el-form-item label="项目名称" required>
          <el-input v-model="newProject.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input 
            v-model="newProject.description" 
            type="textarea" 
            :rows="3"
            placeholder="简要描述项目内容和目标"
          />
        </el-form-item>
        <el-form-item label="涉及学科">
          <el-select v-model="newProject.subjects" multiple placeholder="选择相关学科">
            <el-option label="数学" value="math" />
            <el-option label="语文" value="chinese" />
            <el-option label="英语" value="english" />
            <el-option label="科学" value="science" />
            <el-option label="历史" value="history" />
            <el-option label="地理" value="geography" />
          </el-select>
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="newProject.deadline"
            type="date"
            placeholder="选择截止时间"
          />
        </el-form-item>
        <el-form-item label="邀请教师">
          <el-select v-model="newProject.collaborators" multiple placeholder="邀请协作教师">
            <el-option 
              v-for="teacher in allTeachers"
              :key="teacher.id"
              :label="teacher.name"
              :value="teacher.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateProject = false">取消</el-button>
        <el-button type="primary" @click="createProject">创建项目</el-button>
      </template>
    </el-dialog>

    <!-- 项目详情模态框 -->
    <el-dialog 
      v-model="showProjectDetail" 
      title="项目详情" 
      width="80%"
      class="project-detail-dialog"
    >
      <div v-if="selectedProject" class="project-detail-content">
        <!-- 项目头部信息 -->
        <div class="project-detail-header">
          <div class="project-basic-info">
            <h2>{{ selectedProject.title }}</h2>
            <div class="project-status-info">
              <el-tag :type="getProjectStatusType(selectedProject.status)" size="large">
                {{ getProjectStatusText(selectedProject.status) }}
              </el-tag>
              <span class="creation-date">
                创建于 {{ formatDate(selectedProject.createdAt) }}
              </span>
            </div>
          </div>
        </div>

        <!-- 项目核心信息 -->
        <el-row :gutter="24" class="project-detail-sections">
          <el-col :span="12">
            <el-card class="detail-card">
              <template #header>
                <h3><el-icon><QuestionFilled /></el-icon> 驱动性问题</h3>
              </template>
              <p class="driving-question">{{ selectedProject.drivingQuestion || '暂无设定' }}</p>
            </el-card>
          </el-col>

          <el-col :span="12">
            <el-card class="detail-card">
              <template #header>
                <h3><el-icon><Document /></el-icon> 项目描述</h3>
              </template>
              <p>{{ selectedProject.description || '暂无描述' }}</p>
            </el-card>
          </el-col>
        </el-row>

        <!-- 项目学习信息 -->
        <el-row :gutter="24" class="project-detail-sections">
          <el-col :span="8">
            <el-card class="detail-card">
              <template #header>
                <h3><el-icon><User /></el-icon> 目标年级</h3>
              </template>
              <div class="grade-tags">
                <el-tag 
                  v-for="grade in (selectedProject.targetGrades || [])" 
                  :key="grade" 
                  class="grade-tag"
                >
                  {{ grade }}年级
                </el-tag>
                <span v-if="!selectedProject.targetGrades || selectedProject.targetGrades.length === 0">
                  暂未设置
                </span>
              </div>
            </el-card>
          </el-col>

          <el-col :span="8">
            <el-card class="detail-card">
              <template #header>
                <h3><el-icon><Connection /></el-icon> 学科整合</h3>
              </template>
              <div class="subject-tags">
                <el-tag 
                  v-for="subject in getSubjectsDisplay(selectedProject.subjectIntegration)" 
                  :key="subject"
                  type="info"
                  class="subject-tag"
                >
                  {{ subject }}
                </el-tag>
                <span v-if="getSubjectsCount(selectedProject.subjectIntegration) === 0">
                  暂无学科整合
                </span>
              </div>
            </el-card>
          </el-col>

          <el-col :span="8">
            <el-card class="detail-card">
              <template #header>
                <h3><el-icon><Flag /></el-icon> 学习目标</h3>
              </template>
              <div class="objectives-list">
                <div 
                  v-for="objective in (selectedProject.learningObjectives || [])" 
                  :key="objective.id"
                  class="objective-item"
                >
                  • {{ objective.description || objective }}
                </div>
                <span v-if="!selectedProject.learningObjectives || selectedProject.learningObjectives.length === 0">
                  暂未设置学习目标
                </span>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 项目阶段信息 -->
        <el-card class="detail-card project-phases-card" v-if="selectedProject.phases && selectedProject.phases.length > 0">
          <template #header>
            <h3><el-icon><DataLine /></el-icon> 项目阶段</h3>
          </template>
          <el-timeline class="project-phases-timeline">
            <el-timeline-item 
              v-for="(phase, index) in selectedProject.phases" 
              :key="phase.id || index"
              :timestamp="phase.duration ? `${phase.duration}天` : ''"
              placement="top"
            >
              <h4>{{ phase.title }}</h4>
              <p>{{ phase.description }}</p>
              <div v-if="phase.activities && phase.activities.length > 0" class="phase-activities">
                <strong>活动:</strong>
                <ul>
                  <li v-for="activity in phase.activities" :key="activity">{{ activity }}</li>
                </ul>
              </div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showProjectDetail = false">关闭</el-button>
          <el-button type="primary" @click="editCurrentProject">
            <el-icon><EditPen /></el-icon>
            编辑项目
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 项目编辑模态框 -->
    <el-dialog 
      v-model="showProjectEdit" 
      title="编辑项目" 
      width="90%"
      class="project-edit-dialog"
    >
      <div v-if="editingProject" class="project-edit-content">
        <el-form :model="editingProject" :rules="editFormRules" ref="editFormRef" label-width="120px">
          <el-row :gutter="24">
            <el-col :span="12">
              <el-form-item label="项目名称" prop="title">
                <el-input v-model="editingProject.title" placeholder="请输入项目名称" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="项目状态" prop="status">
                <el-select v-model="editingProject.status" placeholder="选择项目状态">
                  <el-option label="草稿" value="draft" />
                  <el-option label="进行中" value="active" />
                  <el-option label="已完成" value="completed" />
                  <el-option label="已暂停" value="paused" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="驱动性问题" prop="drivingQuestion">
            <el-input 
              v-model="editingProject.drivingQuestion" 
              type="textarea" 
              :rows="2"
              placeholder="请输入驱动性问题" 
            />
          </el-form-item>

          <el-form-item label="项目描述" prop="description">
            <el-input 
              v-model="editingProject.description" 
              type="textarea" 
              :rows="3"
              placeholder="请输入项目描述" 
            />
          </el-form-item>

          <el-row :gutter="24">
            <el-col :span="12">
              <el-form-item label="目标年级">
                <el-select 
                  v-model="editingProject.targetGrades" 
                  multiple 
                  placeholder="选择目标年级"
                  style="width: 100%"
                >
                  <el-option label="1年级" :value="1" />
                  <el-option label="2年级" :value="2" />
                  <el-option label="3年级" :value="3" />
                  <el-option label="4年级" :value="4" />
                  <el-option label="5年级" :value="5" />
                  <el-option label="6年级" :value="6" />
                  <el-option label="7年级" :value="7" />
                  <el-option label="8年级" :value="8" />
                  <el-option label="9年级" :value="9" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="项目标签">
                <el-input 
                  v-model="projectTagsInput" 
                  placeholder="输入标签，用逗号分隔"
                  @blur="updateProjectTags"
                />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="cancelEdit">取消</el-button>
          <el-button type="primary" @click="saveProjectEdit" :loading="savingProject">
            <el-icon><Check /></el-icon>
            保存更改
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  MagicStick,
  DocumentCopy,
  Aim,
  TrendCharts,
  Trophy,
  Monitor,
  DocumentChecked,
  Warning,
  Plus,
  Search,
  User,
  Clock,
  View,
  ArrowLeft,
  Reading,
  ChatDotRound,
  VideoCamera,
  Share,
  ChatSquare,
  Calendar,
  Bell,
  Message,
  QuestionFilled,
  Document,
  Connection,
  Flag,
  DataLine,
  EditPen,
  Check,
  Delete
} from '@element-plus/icons-vue'
import type { 
  PBLProject, 
  ProjectHealthMetrics, 
  AIInsight,
  WizardStep
} from '@/types'

import ProjectWizard from '@/components/pbl/ProjectWizard.vue'
import { pblAIService, type AIInsight as PBLInsight, type ProjectDesignRequest } from '@/services/pblAIService'
import { projectService } from '@/services/projectService'

interface PBLStatistics {
  activeProjects: number
  newThisWeek: number
  avgEngagement: number
  engagementTrend: string
  learningOutcomes: number
  outcomesTrend: string
  pendingInsights: number
  insightsTrend: string
}

interface HealthAlert {
  id: string
  title: string
  description: string
  severity: 'low' | 'medium' | 'high'
  projectId: string
  actionRequired: boolean
}

interface RecentActivity {
  id: string
  title: string
  description: string
  timestamp: string
  type: 'primary' | 'success' | 'warning' | 'danger'
  projectName: string
  projectId: string
}

interface Teacher {
  id: string
  name: string
  subject: string
  grade: string
  avatar: string
  online: boolean
}

interface Message {
  id: string
  sender: {
    id: string
    name: string
    avatar: string
  }
  content: string
  time: string
  type: string
  read: boolean
}

interface Task {
  id: string
  title: string
  time: string
  priority: 'high' | 'medium' | 'low'
  completed: boolean
}

// 响应式数据
const activeTab = ref('overview')
const showWizard = ref(false)
const showProjectDetail = ref(false)
const showProjectEdit = ref(false)
const editingProject = ref<PBLProject | null>(null)
const projectTagsInput = ref('')
const savingProject = ref(false)
const editFormRef = ref()

// 表单验证规则
const editFormRules = {
  title: [
    { required: true, message: '请输入项目名称', trigger: 'blur' },
    { min: 2, max: 50, message: '项目名称长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  drivingQuestion: [
    { required: true, message: '请输入驱动性问题', trigger: 'blur' }
  ]
}
const selectedProject = ref<PBLProject | null>(null)
const showCreateProject = ref(false)
const selectedDate = ref(new Date())

// 新项目表单数据
const newProject = ref({
  name: '',
  description: '',
  subjects: [] as string[],
  deadline: null as Date | null,
  collaborators: [] as string[]
})

// 项目列表数据
const userProjects = ref<PBLProject[]>([])
const loadingProjects = ref(false)


// PBL统计数据
const pblStats = reactive<PBLStatistics>({
  activeProjects: 8,
  newThisWeek: 3,
  avgEngagement: 87,
  engagementTrend: '上升 +5%',
  learningOutcomes: 92,
  outcomesTrend: '保持稳定',
  pendingInsights: 4,
  insightsTrend: '新增 2 条'
})

// 健康警报
const healthAlerts = ref<HealthAlert[]>([
  {
    id: '1',
    title: '学生参与度下降',
    description: '“环保科技项目”中有 3 名学生近两周参与度低于 60%',
    severity: 'medium',
    projectId: 'proj-001',
    actionRequired: true
  },
  {
    id: '2',
    title: '里程碑即将到期',
    description: '“数学建模项目”的中期汇报将在 3 天后到期',
    severity: 'high',
    projectId: 'proj-002',
    actionRequired: true
  }
])

// AI洞察
const aiInsights = ref<AIInsight[]>([
  {
    id: '1',
    type: 'recommendation',
    title: '建议增加互动环节',
    description: '基于学生参与数据，建议在环保项目中增加更多动手实验',
    confidence: 85,
    impact: 'medium',
    actionable: true,
    suggestions: ['添加水质检测实验', '组织实地调研活动'],
    dataPoints: ['参与度数据', '学生反馈'],
    generatedAt: '2024-01-15 10:30'
  },
  {
    id: '2',
    type: 'optimization',
    title: '优化评估方式',
    description: '当前评估过于依赖书面作业，建议增加口头展示和同伴评价',
    confidence: 78,
    impact: 'high',
    actionable: true,
    suggestions: ['设计展示环节', '引入同伴互评'],
    dataPoints: ['评估数据分析', '教学效果追踪'],
    generatedAt: '2024-01-15 09:15'
  }
])

// 最近活动
const recentActivities = ref<RecentActivity[]>([
  {
    id: '1',
    title: '项目里程碑更新',
    description: '“智能城市设计”项目完成了第二阶段的研究报告',
    timestamp: '2024-01-15 14:30',
    type: 'success',
    projectName: '智能城市设计',
    projectId: 'proj-001'
  },
  {
    id: '2',
    title: '学生反馈提交',
    description: '收到 12 份关于项目难度调整的学生建议',
    timestamp: '2024-01-15 13:15',
    type: 'warning',
    projectName: '环保科技项目',
    projectId: 'proj-002'
  },
  {
    id: '3',
    title: '跨学科协作启动',
    description: '数学和物理老师开始共同设计“力学与建筑”主题项目',
    timestamp: '2024-01-15 11:45',
    type: 'primary',
    projectName: '力学与建筑',
    projectId: 'proj-003'
  }
])

const collaboratingTeachers = ref<Teacher[]>([
  {
    id: '1',
    name: '张明华',
    subject: '数学',
    grade: '初二',
    avatar: '',
    online: true
  },
  {
    id: '2',
    name: '李春燕',
    subject: '科学',
    grade: '初二',
    avatar: '',
    online: true
  },
  {
    id: '3',
    name: '王建国',
    subject: '历史',
    grade: '初三',
    avatar: '',
    online: false
  },
  {
    id: '4',
    name: '刘小红',
    subject: '地理',
    grade: '初一',
    avatar: '',
    online: true
  }
])

const recentMessages = ref<Message[]>([
  {
    id: '1',
    sender: { id: '1', name: '张明华', avatar: '' },
    content: '关于数学建模项目的实验数据收集，我们需要讨论一下具体方案。',
    time: '2024-01-15 14:30',
    type: '项目协作',
    read: false
  },
  {
    id: '2',
    sender: { id: '2', name: '李春燕', avatar: '' },
    content: '学生对科学实验很感兴趣，建议增加更多互动环节。',
    time: '2024-01-15 13:45',
    type: '教学反馈',
    read: false
  },
  {
    id: '3',
    sender: { id: '3', name: '教务处', avatar: '' },
    content: '下周三将进行跨学科教学观摩活动，请各位老师做好准备。',
    time: '2024-01-15 10:20',
    type: '通知公告',
    read: true
  }
])

const announcements = ref([
  {
    id: '1',
    title: '跨学科教学研讨会',
    content: '本周五下午2:00在会议室召开',
    time: '2024-01-15 09:00'
  },
  {
    id: '2',
    title: '项目成果展示',
    content: '请各项目组准备展示材料',
    time: '2024-01-14 16:30'
  }
])

const todayTasks = ref<Task[]>([
  {
    id: '1',
    title: '准备数学建模项目会议',
    time: '14:00',
    priority: 'high',
    completed: false
  },
  {
    id: '2',
    title: '审核学生实验报告',
    time: '16:00',
    priority: 'medium',
    completed: false
  },
  {
    id: '3',
    title: '与李老师讨论教学方案',
    time: '17:30',
    priority: 'medium',
    completed: true
  }
])

const allTeachers = ref([
  { id: '1', name: '张明华' },
  { id: '2', name: '李春燕' },
  { id: '3', name: '王建国' },
  { id: '4', name: '刘小红' }
])

// 计算属性 - 暂时保留给后续扩展
const filteredAlerts = computed(() => {
  return healthAlerts.value.filter(alert => alert.actionRequired)
})

// 方法
const handleTabChange = (tabName: string) => {
  console.log('切换到标签页:', tabName)
}

const startProjectWizard = () => {
  showWizard.value = true
}

const exitWizard = () => {
  showWizard.value = false
}


const handleWizardComplete = async (project: PBLProject) => {
  console.log('项目创建完成:', project)
  
  // 将新项目添加到本地列表中
  userProjects.value.unshift(project)
  
  // 更新统计数据
  pblStats.activeProjects = userProjects.value.length
  pblStats.newThisWeek = pblStats.newThisWeek + 1
  
  ElMessage.success(`项目 "${project.title}" 创建成功并已保存！`)
  showWizard.value = false
  
  // 切换到项目管理标签显示新创建的项目
  activeTab.value = 'projects'
}

// 加载用户项目列表
const loadProjects = async () => {
  loadingProjects.value = true
  try {
    const projects = await projectService.getUserProjects()
    console.log('加载的项目列表:', projects)
    
    // 转换数据格式以匹配PBLProject接口
    userProjects.value = projects.map(p => ({
      id: p.id,
      title: p.title,
      description: p.description || '',
      drivingQuestion: p.driving_question || '',
      learningObjectives: p.learning_objectives || [],
      subjectIntegration: p.subject_integration?.map(s => ({ subject: s, level: 'core' })) || [],
      targetGrades: p.target_grades || [],
      phases: [],
      milestones: [],
      timeline: {
        startDate: new Date().toISOString(),
        endDate: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
        phases: [],
        milestones: [],
        holidays: [],
        bufferDays: 3
      },
      leadTeacher: {
        id: p.lead_teacher_id,
        username: 'teacher',
        email: 'teacher@example.com',
        role: 'teacher',
        profile: {
          first_name: '教师',
          last_name: '用户',
          language_preference: 'zh'
        },
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        subjects: [],
        classes: [],
        students: []
      },
      collaboratingTeachers: [],
      studentGroups: [],
      assessmentPlan: {
        formativeAssessments: [],
        summativeAssessments: [],
        peerAssessments: [],
        selfReflections: [],
        portfolioRequirements: [],
        gradingPolicy: {
          weightDistribution: {},
          passingGrade: 60,
          extraCreditAllowed: true,
          lateSubmissionPolicy: '扣分制',
          revisionPolicy: '允许修订'
        }
      },
      rubrics: [],
      aiInsights: [],
      healthMetrics: {
        overallHealth: 100,
        engagement: {
          averageParticipation: 0,
          activeStudents: 0,
          totalStudents: 0,
          lowEngagementAlerts: [],
          peakActivityTimes: []
        },
        progress: {
          onTimeCompletion: 0,
          milestoneDelay: 0,
          qualityScore: 0,
          effortDistribution: {}
        },
        collaboration: {
          teamworkScore: 0,
          communicationFrequency: 0,
          conflictLevel: 0,
          leadershipDistribution: 0
        },
        learning: {
          objectiveAchievement: {},
          skillDevelopment: {},
          knowledgeRetention: 0,
          transferability: 0
        },
        lastUpdated: new Date().toISOString()
      },
      status: p.status as 'draft' | 'active' | 'completed',
      createdAt: p.created_at,
      updatedAt: p.updated_at,
      tags: p.tags || []
    }))
    
    // 更新统计数据
    pblStats.activeProjects = userProjects.value.length
    
  } catch (error) {
    console.error('加载项目失败:', error)
    ElMessage.error('加载项目列表失败')
  } finally {
    loadingProjects.value = false
  }
}

const openProgressCenter = () => {
  activeTab.value = 'progress'
}

const openAssessmentCenter = () => {
  activeTab.value = 'assessment'
}

const handleAlert = (alert: HealthAlert) => {
  console.log('处理警报:', alert)
  ElMessage.info(`正在处理警报: ${alert.title}`)
  // TODO: 实现具体的警报处理逻辑
}

const applyInsight = (insight: AIInsight) => {
  console.log('应用AI洞察:', insight)
  ElMessage.success(`已应用建议: ${insight.title}`)
  // TODO: 实现具体的洞察应用逻辑
}


const optimizeCurrentProject = async (projectId: string) => {
  try {
    console.log('🔧 [CollaborationHub] 优化当前项目...')
    
    // 模拟项目数据
    const optimizationRequest = {
      projectId,
      currentPhase: '实施阶段',
      studentEngagement: [85, 78, 92, 65, 88, 76, 90, 82],
      learningProgress: [80, 85, 75, 90, 82, 78, 88, 92],
      challenges: ['部分学生参与度不高', '时间管理困难', '资源配置不均'],
      feedback: ['希望增加更多实践活动', '评估方式需要多样化', '需要更清晰的指导']
    }
    
    const insights = await pblAIService.optimizeProject(optimizationRequest)
    
    console.log('✅ [CollaborationHub] 项目优化建议:', insights)
    
    // 更新AI洞察列表
    aiInsights.value = [
      ...aiInsights.value,
      ...insights.map(insight => ({
        id: insight.id,
        type: insight.type,
        title: insight.title,
        description: insight.description,
        confidence: insight.confidence,
        impact: insight.impact,
        actionable: insight.actionable,
        suggestions: insight.suggestions,
        dataPoints: insight.dataPoints,
        generatedAt: insight.generatedAt
      }))
    ]
    
    ElMessage.success(`生成了 ${insights.length} 条优化建议`)
    
  } catch (error) {
    console.error('❌ [CollaborationHub] 项目优化失败:', error)
    ElMessage.error('项目优化分析失败')
  }
}

const selectProject = (project: PBLProject) => {
  selectedProject.value = project
  console.log('选择项目:', project)
  // TODO: 跳转到项目详情页
}

const getProjectStatusType = (status: string) => {
  const types = {
    active: 'success',
    completed: 'primary',
    paused: 'warning'
  }
  return types[status as keyof typeof types] || 'info'
}

const getProjectStatusText = (status: string) => {
  const texts = {
    draft: '草稿',
    active: '进行中',
    completed: '已完成', 
    paused: '已暂停'
  }
  return texts[status as keyof typeof texts] || '未知'
}

// 年级显示辅助函数
const getGradesDisplay = (targetGrades: any) => {
  if (!targetGrades) return '未设置'
  if (Array.isArray(targetGrades)) {
    if (targetGrades.length === 0) return '未设置'
    return targetGrades.map(grade => `${grade}年级`).join(', ')
  }
  return '未设置'
}

// 学科显示辅助函数
const getSubjectsDisplay = (subjectIntegration: any) => {
  if (!subjectIntegration || !Array.isArray(subjectIntegration)) {
    return []
  }
  return subjectIntegration.slice(0, 3).map(item => {
    if (typeof item === 'string') return item
    if (item && typeof item === 'object') {
      return item.subject || item.name || '未知学科'
    }
    return '未知学科'
  })
}

// 学科数量辅助函数
const getSubjectsCount = (subjectIntegration: any) => {
  if (!subjectIntegration || !Array.isArray(subjectIntegration)) {
    return 0
  }
  return subjectIntegration.length
}


const startChat = (teacher: Teacher) => {
  console.log('开始与教师聊天:', teacher)
  // TODO: 打开聊天窗口
}

const viewTeacherProfile = (teacher: Teacher) => {
  console.log('查看教师资料:', teacher)
  // TODO: 显示教师详细资料
}

const inviteTeacher = () => {
  console.log('邀请教师')
  // TODO: 显示邀请教师弹窗
}

const createMeeting = () => {
  console.log('发起会议')
  // TODO: 创建在线会议
}

const shareResource = () => {
  console.log('共享资源')
  // TODO: 打开资源共享界面
}

const createDiscussion = () => {
  console.log('创建讨论话题')
  // TODO: 创建讨论话题
}

const scheduleEvent = () => {
  console.log('安排活动')
  // TODO: 打开活动安排界面
}

const createProject = () => {
  console.log('创建项目')
  // TODO: 实现项目创建逻辑
  showCreateProject.value = false
}

const formatTime = (time: string) => {
  return new Date(time).toLocaleString()
}

const getEventsForDate = (date: Date) => {
  // 模拟获取指定日期的事件
  return [
    { id: '1', type: 'meeting' },
    { id: '2', type: 'deadline' }
  ]
}

const updateTaskStatus = (task: Task) => {
  console.log('更新任务状态:', task)
  // TODO: 同步任务状态到后端
}

const getTaskPriorityType = (priority: string | undefined) => {
  if (!priority) return 'info'
  
  const types = {
    high: 'danger',
    medium: 'warning',
    low: 'success'
  }
  return types[priority as keyof typeof types] || 'info'
}

const addTask = () => {
  console.log('添加任务')
  // TODO: 显示添加任务弹窗
}

const formatDate = (dateString: string) => {
  try {
    const date = new Date(dateString)
    return date.toLocaleDateString('zh-CN')
  } catch (error) {
    return '未知'
  }
}

const viewProject = (project: PBLProject) => {
  console.log('查看项目详情:', project)
  selectedProject.value = project
  showProjectDetail.value = true
}

const editProject = (project: PBLProject) => {
  console.log('编辑项目:', project)
  editingProject.value = { ...project }
  projectTagsInput.value = (project.tags || []).join(', ')
  showProjectEdit.value = true
}

// 从项目详情页直接进入编辑
const editCurrentProject = () => {
  if (selectedProject.value) {
    showProjectDetail.value = false
    editProject(selectedProject.value)
  }
}

// 保存项目编辑
const saveProjectEdit = async () => {
  if (!editingProject.value) return
  
  try {
    await editFormRef.value?.validate()
    savingProject.value = true

    // 处理标签
    const tags = projectTagsInput.value
      .split(',')
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0)
    
    editingProject.value.tags = tags
    editingProject.value.updatedAt = new Date().toISOString()

    // 更新本地数据
    const index = userProjects.value.findIndex(p => p.id === editingProject.value!.id)
    if (index > -1) {
      userProjects.value[index] = { ...editingProject.value }
    }

    // 如果是localStorage中的项目，同时更新localStorage
    if (editingProject.value.id.startsWith('mock-')) {
      const savedProjects = JSON.parse(localStorage.getItem('mockProjects') || '[]')
      const projectIndex = savedProjects.findIndex((p: any) => p.id === editingProject.value!.id)
      if (projectIndex > -1) {
        savedProjects[projectIndex] = editingProject.value
        localStorage.setItem('mockProjects', JSON.stringify(savedProjects))
      }
    }

    // TODO: 调用API保存到服务器
    // await projectService.updateProject(editingProject.value.id, editingProject.value)

    ElMessage.success(`项目 "${editingProject.value.title}" 更新成功！`)
    showProjectEdit.value = false
    editingProject.value = null

  } catch (error) {
    console.error('保存项目失败:', error)
    ElMessage.error('保存项目失败，请重试')
  } finally {
    savingProject.value = false
  }
}

// 取消编辑
const cancelEdit = () => {
  showProjectEdit.value = false
  editingProject.value = null
  projectTagsInput.value = ''
}

// 更新项目标签
const updateProjectTags = () => {
  if (!editingProject.value) return
  
  const tags = projectTagsInput.value
    .split(',')
    .map(tag => tag.trim())
    .filter(tag => tag.length > 0)
  
  editingProject.value.tags = tags
}

const deleteProject = async (project: PBLProject) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除项目 "${project.title}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    // 如果是mock项目，从localStorage中删除
    if (project.id.startsWith('mock-')) {
      const savedProjects = JSON.parse(localStorage.getItem('mockProjects') || '[]')
      const filteredProjects = savedProjects.filter((p: any) => p.id !== project.id)
      localStorage.setItem('mockProjects', JSON.stringify(filteredProjects))
      
      // 从本地列表中移除
      const index = userProjects.value.findIndex(p => p.id === project.id)
      if (index > -1) {
        userProjects.value.splice(index, 1)
      }
      
      // 更新统计数据
      pblStats.activeProjects = userProjects.value.length
      
      ElMessage.success('项目删除成功')
    } else {
      // TODO: 调用真实的删除API
      await projectService.deleteProject(project.id)
      
      // 从本地列表中移除
      const index = userProjects.value.findIndex(p => p.id === project.id)
      if (index > -1) {
        userProjects.value.splice(index, 1)
      }
      
      // 更新统计数据
      pblStats.activeProjects = userProjects.value.length
      
      ElMessage.success('项目删除成功')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除项目失败:', error)
      ElMessage.error('删除项目失败')
    }
  }
}

onMounted(() => {
  console.log('协作管理中心组件已挂载')
  // 加载用户项目
  loadProjects()
})
</script>

<style scoped>
.project-based-learning {
  padding: 24px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 14px;
  color: #666;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.pbl-overview {
  margin-bottom: 32px;
}

.overview-cards {
  margin-bottom: 0;
}

.overview-card {
  transition: all 0.3s ease;
  border-radius: 16px;
  overflow: hidden;
}

.overview-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.1);
}

.overview-card.active-projects .card-icon {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.overview-card.student-engagement .card-icon {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.overview-card.learning-outcomes .card-icon {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.overview-card.ai-insights .card-icon {
  background: linear-gradient(135deg, #43e97b, #38f9d7);
}

.overview-card {
  margin-bottom: 0;
}

.overview-card .el-card__body {
  padding: 20px;
}

.card-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.card-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.card-icon.projects {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.card-icon.teachers {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.card-icon.messages {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.card-icon.tasks {
  background: linear-gradient(135deg, #43e97b, #38f9d7);
}

.card-info {
  flex: 1;
}

.card-value {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  margin-bottom: 4px;
}

.card-label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.card-trend {
  font-size: 12px;
  color: #28a745;
  font-weight: 500;
  margin-top: 4px;
}

.main-content {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.pbl-tabs {
  padding: 24px;
}

.pbl-tabs .el-tabs__content {
  padding-top: 24px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

/* 快速行动区域样式 */
.quick-actions {
  margin-bottom: 32px;
}

.action-card {
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 16px;
  border: 2px solid transparent;
}

.action-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(102, 126, 234, 0.15);
  border-color: var(--el-color-primary);
}

.action-content {
  text-align: center;
  padding: 24px;
}

.action-icon {
  font-size: 48px;
  color: var(--el-color-primary);
  margin-bottom: 16px;
}

.action-content h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.action-content p {
  margin: 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

/* 健康监控样式 */
.health-monitor {
  margin-bottom: 32px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  padding-left: 12px;
  border-left: 4px solid var(--el-color-primary);
}

.alert-list, .insights-list {
  max-height: 300px;
  overflow-y: auto;
}

.alert-item, .insight-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 12px;
  background: #f8f9fa;
  transition: all 0.3s ease;
}

.alert-item:hover, .insight-item:hover {
  background: #e9ecef;
  transform: translateX(4px);
}

.alert-item.medium {
  border-left: 4px solid #f39c12;
}

.alert-item.high {
  border-left: 4px solid #e74c3c;
}

.alert-content, .insight-content {
  flex: 1;
}

.alert-title, .insight-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.alert-description, .insight-description {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
}

.insight-confidence {
  color: #28a745;
  font-size: 12px;
  font-weight: 500;
  margin-top: 4px;
}

/* 最近活动样式 */
.recent-activity {
  background: white;
  padding: 24px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.activity-content h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.activity-content p {
  margin: 0 0 8px 0;
  color: #666;
  font-size: 14px;
  line-height: 1.4;
}


/* 项目管理样式 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.filters {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.filters .el-select,
.filters .el-input {
  width: 200px;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.project-card {
  cursor: pointer;
  transition: all 0.3s ease;
}

.project-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.project-title {
  font-weight: 600;
  font-size: 16px;
  color: #333;
}

.project-content {
  padding-top: 12px;
}

.project-description {
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
  line-height: 1.5;
}

.project-highlights {
  margin-bottom: 16px;
}

.highlight-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 12px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
  border-radius: 8px;
  border-left: 3px solid var(--el-color-primary);
}

.highlight-item .el-icon {
  color: var(--el-color-primary);
  font-size: 16px;
  margin-top: 2px;
  flex-shrink: 0;
}

.highlight-text {
  font-size: 13px;
  color: #555;
  line-height: 1.4;
  font-style: italic;
}

/* 空状态样式 */
.empty-projects {
  padding: 40px 0;
}

.empty-icon {
  margin-bottom: 20px;
}

.empty-icon .el-icon {
  color: #d0d0d0;
}

.empty-content {
  margin-bottom: 24px;
}

.empty-content h3 {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.empty-content p {
  margin: 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.empty-actions {
  margin-top: 24px;
}

.project-details {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #666;
}

.project-progress {
  margin-bottom: 16px;
}

.project-members {
  display: flex;
  justify-content: flex-end;
}

/* 团队协作样式 */
.team-card,
.tools-card {
  height: 500px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.teacher-list {
  max-height: 400px;
  overflow-y: auto;
}

.teacher-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 8px;
  transition: background-color 0.3s;
}

.teacher-item:hover {
  background-color: #f5f7fa;
}

.teacher-info {
  flex: 1;
}

.teacher-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.teacher-subject {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.teacher-actions {
  display: flex;
  gap: 8px;
}

.collaboration-tools {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border: 1px dashed #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.tool-item:hover {
  border-color: #4facfe;
  background-color: #f0f9ff;
}

/* 沟通中心样式 */
.messages-card {
  height: 500px;
}

.message-list {
  max-height: 400px;
  overflow-y: auto;
}

.message-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 12px;
  transition: background-color 0.3s;
}

.message-item.unread {
  background-color: #f0f9ff;
  border-left: 3px solid #4facfe;
}

.message-item:hover {
  background-color: #f5f7fa;
}

.message-content {
  flex: 1;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.sender-name {
  font-weight: 600;
  color: #333;
}

.message-time {
  font-size: 12px;
  color: #999;
}

.message-text {
  color: #666;
  line-height: 1.4;
  margin-bottom: 8px;
}

.message-meta {
  display: flex;
  justify-content: flex-start;
}

.announcements-card {
  height: 500px;
}

.announcement-list {
  max-height: 400px;
  overflow-y: auto;
}

.announcement-item {
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 12px;
  background-color: #f8f9fa;
}

.announcement-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.announcement-icon {
  color: #4facfe;
}

.announcement-title {
  font-weight: 600;
  color: #333;
}

.announcement-content {
  color: #666;
  font-size: 14px;
  margin-bottom: 8px;
}

.announcement-time {
  font-size: 12px;
  color: #999;
}

/* 日程管理样式 */
.calendar-card,
.tasks-card {
  height: 600px;
}

.calendar-cell {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.date-number {
  font-weight: 600;
}

.date-events {
  display: flex;
  gap: 2px;
}

.event-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background-color: #ddd;
}

.event-dot.meeting {
  background-color: #4facfe;
}

.event-dot.deadline {
  background-color: #f56565;
}

.task-list {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 16px;
}

.task-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 8px;
  background-color: #f8f9fa;
}

.task-content {
  flex: 1;
}

.task-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.task-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-time {
  font-size: 12px;
  color: #666;
}

.add-task-btn {
  width: 100%;
}

/* 智能设计区域样式 */
.design-section {
  margin-bottom: 32px;
}

.design-card {
  border-radius: 20px;
  border: none;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.design-card .el-card__body {
  padding: 40px;
}

.design-header {
  text-align: center;
  margin-bottom: 32px;
}

.design-title {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-bottom: 12px;
}

.design-icon {
  font-size: 32px;
  color: #f0f9ff;
}

.design-title h3 {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
  color: white;
}

.design-subtitle {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
  line-height: 1.6;
}

.design-features {
  margin-bottom: 40px;
}

.feature-item {
  text-align: center;
  padding: 24px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-4px);
}

.feature-icon {
  font-size: 40px;
  color: #f0f9ff;
  margin-bottom: 16px;
}

.feature-item h4 {
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 12px 0;
  color: white;
}

.feature-item p {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
  margin: 0;
  line-height: 1.5;
}

.design-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.start-design-btn {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
  border: none;
  border-radius: 12px;
  padding: 16px 32px;
  font-size: 16px;
  font-weight: 600;
  box-shadow: 0 8px 24px rgba(79, 172, 254, 0.3);
  transition: all 0.3s ease;
}

.start-design-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 32px rgba(79, 172, 254, 0.4);
}

/* 全屏向导样式 */
.wizard-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 2000;
  background: #f5f7fa;
  overflow-y: auto;
}

.wizard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 40px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.wizard-header h2 {
  font-size: 24px;
  font-weight: 700;
  color: #333;
  margin: 0;
}

.exit-btn {
  font-size: 16px;
  color: #666;
  padding: 8px 16px;
}

.exit-btn:hover {
  background: #f0f2f5;
  color: #409eff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .project-based-learning {
    padding: 12px;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
    padding: 20px;
  }

  .design-card .el-card__body {
    padding: 24px;
  }

  .design-title h3 {
    font-size: 24px;
  }

  .design-actions {
    flex-direction: column;
    align-items: center;
  }

  .start-design-btn {
    width: 100%;
    max-width: 280px;
  }

  .wizard-header {
    padding: 16px 20px;
  }

  .wizard-header h2 {
    font-size: 20px;
  }

  .filters {
    justify-content: center;
  }

  .filters .el-select,
  .filters .el-input {
    width: 150px;
  }

  .projects-grid {
    grid-template-columns: 1fr;
  }

  .project-details {
    flex-direction: column;
    gap: 8px;
  }

  .pbl-tabs {
    padding: 16px;
  }
}

.avatar-group {
  display: flex;
  align-items: center;
}

.more-members {
  margin-left: 8px;
  font-size: 12px;
  color: #909399;
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 10px;
}

</style>