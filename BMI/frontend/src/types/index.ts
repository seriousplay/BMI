// User Types
export interface User {
  id: string
  username: string
  email: string
  role: UserRole
  profile: UserProfile
  created_at: string
  updated_at: string
}

export type UserRole = 'student' | 'teacher' | 'parent' | 'admin'

export interface UserProfile {
  first_name: string
  last_name: string
  avatar_url?: string
  date_of_birth?: string
  grade_level?: number
  school_id?: string
  language_preference: 'en' | 'zh' | 'auto'
}

// Auth Types
export interface LoginCredentials {
  username: string
  password: string
}

export interface RegisterData extends LoginCredentials {
  username: string
  role: UserRole
  profile: Omit<UserProfile, 'avatar_url'>
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

// Student Types
export interface Student extends User {
  role: 'student'
  parent_ids: string[]
  teacher_ids: string[]
  current_courses: Course[]
  learning_progress: LearningProgress
}

export interface LearningProgress {
  total_study_time: number
  courses_completed: number
  achievements: Achievement[]
  skill_levels: SkillLevel[]
  weekly_goals: WeeklyGoal[]
}

export interface Achievement {
  id: string
  title: string
  description: string
  icon: string
  earned_at: string
  category: 'academic' | 'participation' | 'creativity' | 'leadership'
}

export interface SkillLevel {
  subject: string
  level: number
  max_level: number
  progress: number
  last_updated: string
}

export interface WeeklyGoal {
  id: string
  title: string
  description: string
  target_value: number
  current_value: number
  unit: string
  deadline: string
  status: 'active' | 'completed' | 'overdue'
}

// Teacher Types
export interface Teacher extends User {
  role: 'teacher'
  subjects: string[]
  classes: Class[]
  students: Student[]
}

export interface Class {
  id: string
  name: string
  subject: string
  grade_level: number
  student_count: number
  created_at: string
}

// Parent Types
export interface Parent extends User {
  role: 'parent'
  children: Student[]
}

// Course Types
export interface Course {
  id: string
  title: string
  description: string
  subject: string
  grade_level: number
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  duration_hours: number
  thumbnail_url?: string
  instructor: Teacher
  modules: CourseModule[]
  enrollment_count: number
  rating: number
  created_at: string
  progress?: number  // Add optional progress property for dashboard views
}

export interface CourseModule {
  id: string
  title: string
  description: string
  order: number
  lessons: Lesson[]
  estimated_duration: number
}

export interface Lesson {
  id: string
  title: string
  type: 'video' | 'text' | 'quiz' | 'assignment' | 'ai_tutor'
  content_url?: string
  duration: number
  completed: boolean
}

// AI Tutor Types
export interface AITutorSession {
  id: string
  student_id: string
  subject: string
  start_time: string
  end_time?: string
  status: 'active' | 'completed' | 'paused'
  messages: ChatMessage[]
}

export interface ChatMessage {
  id: string
  sender: 'student' | 'ai_tutor'
  content: string
  timestamp: string
  type: 'text' | 'image' | 'file' | 'code' | 'math'
  metadata?: Record<string, any>
  liked?: boolean  // Add optional liked property for message reactions
}

// Analytics Types
export interface ProgressReport {
  student_id: string
  period: 'week' | 'month' | 'semester' | 'year'
  overall_score: number
  subject_scores: Record<string, number>
  strengths: string[]
  areas_for_improvement: string[]
  recommendations: string[]
  generated_at: string
}

export interface ActivityLog {
  id: string
  user_id: string
  action: string
  resource_type: string
  resource_id: string
  timestamp: string
  duration?: number
  metadata?: Record<string, any>
}

// API Response Types
export interface ApiResponse<T = any> {
  success: boolean
  data: T
  message?: string
  errors?: Record<string, string[]>
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

// Form Types
export interface FormField {
  name: string
  label: string
  type: 'text' | 'email' | 'password' | 'select' | 'textarea' | 'date' | 'number'
  required: boolean
  validation?: ValidationRule[]
  options?: SelectOption[]
}

export interface SelectOption {
  label: string
  value: string | number
}

export interface ValidationRule {
  type: 'required' | 'email' | 'min' | 'max' | 'pattern'
  value?: string | number
  message: string
}

// UI State Types
export interface UIState {
  loading: boolean
  sidebarCollapsed: boolean
  theme: 'light' | 'dark' | 'auto'
  notifications: Notification[]
}

export interface Notification {
  id: string
  type: 'info' | 'success' | 'warning' | 'error'
  title: string
  message: string
  timestamp: string
  read: boolean
  action?: NotificationAction
}

export interface NotificationAction {
  label: string
  url: string
}

// Error Types
export interface ApiError {
  code: string
  message: string
  details?: Record<string, any>
}

// Dashboard Types
export interface DashboardWidget {
  id: string
  title: string
  type: 'chart' | 'stat' | 'list' | 'calendar' | 'ai_chat'
  data: any
  config: Record<string, any>
  position: {
    x: number
    y: number
    width: number
    height: number
  }
}

// ===========================
// Project-Based Learning Types
// ===========================

// Core PBL Project Model
export interface PBLProject {
  id: string
  title: string
  drivingQuestion: string
  description: string
  
  // Educational Design
  learningObjectives: LearningObjective[]
  subjectIntegration: SubjectIntegration[]
  targetGrades: number[]
  
  // Project Management
  phases: ProjectPhase[]
  milestones: Milestone[]
  timeline: ProjectTimeline
  
  // Participants
  leadTeacher: Teacher
  collaboratingTeachers: Teacher[]
  studentGroups: StudentGroup[]
  
  // Assessment
  assessmentPlan: AssessmentPlan
  rubrics: Rubric[]
  
  // AI and Analytics
  aiInsights: AIInsight[]
  healthMetrics: ProjectHealthMetrics
  
  // Status and Metadata
  status: 'draft' | 'active' | 'completed' | 'archived' | 'paused'
  createdAt: string
  updatedAt: string
  tags: string[]
}

// Learning Objectives and Standards
export interface LearningObjective {
  id: string
  type: 'knowledge' | 'skill' | 'competency' | 'attitude'
  description: string
  curriculumStandards: string[]
  coreCompetencies: string[]
  assessmentCriteria: string[]
  weight: number
  measurable: boolean
  timeBound: boolean
}

// Cross-disciplinary Integration
export interface SubjectIntegration {
  id: string
  subjects: Subject[]
  integrationLevel: 'surface' | 'moderate' | 'deep'
  integrationType: 'thematic' | 'conceptual' | 'methodological' | 'practical'
  knowledgeConnections: KnowledgeConnection[]
  collaborativeActivities: Activity[]
  sharedAssessments: Assessment[]
}

export interface Subject {
  id: string
  name: string
  code: string
  concepts: string[]
  skills: string[]
  teacherId?: string
  icon?: string
}

export interface KnowledgeConnection {
  id: string
  fromConcept: string
  toConcept: string
  connectionType: 'causal' | 'analogical' | 'sequential' | 'categorical'
  strength: number // 0-1
  examples: string[]
}

// Project Phases and Timeline
export interface ProjectPhase {
  id: string
  name: string
  description: string
  order: number
  activities: Activity[]
  duration: number // in days
  dependencies: string[]
  learningGoals: string[]
  milestones: string[]
  status: 'not_started' | 'in_progress' | 'completed' | 'blocked'
}

export interface Activity {
  id: string
  title: string
  description: string
  type: 'research' | 'experiment' | 'discussion' | 'creation' | 'presentation' | 'reflection'
  format: 'individual' | 'group' | 'class' | 'mixed'
  duration: number // in minutes
  resources: Resource[]
  instructions: string[]
  deliverables: string[]
  assessmentPoints: string[]
}

export interface ProjectTimeline {
  startDate: string
  endDate: string
  phases: PhaseSchedule[]
  milestones: MilestoneSchedule[]
  holidays: Holiday[]
  bufferDays: number
}

export interface PhaseSchedule {
  phaseId: string
  startDate: string
  endDate: string
  isFlexible: boolean
}

export interface MilestoneSchedule {
  milestoneId: string
  dueDate: string
  reminderDays: number[]
}

// Milestones and Progress Tracking
export interface Milestone {
  id: string
  title: string
  description: string
  type: 'checkpoint' | 'deliverable' | 'presentation' | 'reflection'
  dueDate: string
  requirements: string[]
  successCriteria: string[]
  status: 'pending' | 'in_progress' | 'completed' | 'overdue'
  submittedGroups: string[]
  feedback: MilestoneFeedback[]
}

export interface MilestoneFeedback {
  groupId: string
  feedback: string
  score?: number
  submittedAt: string
  reviewedAt?: string
  reviewerId: string
}

// Student Groups and Collaboration
export interface StudentGroup {
  id: string
  name: string
  members: Student[]
  roles: GroupRole[]
  leader?: string
  progress: GroupProgress
  collaboration: CollaborationMetrics
  artifacts: GroupArtifact[]
}

export interface GroupRole {
  studentId: string
  role: 'project_manager' | 'researcher' | 'designer' | 'presenter' | 'technical_lead'
  responsibilities: string[]
  skills: string[]
}

export interface GroupProgress {
  overallProgress: number // 0-100
  phaseProgress: Record<string, number>
  milestonesCompleted: number
  milestonesTotal: number
  lastActivity: string
  engagement: number // 0-100
}

export interface CollaborationMetrics {
  communicationFrequency: number
  taskDistribution: Record<string, number>
  conflictInstances: number
  peerRatings: PeerRating[]
  teacherObservations: string[]
}

export interface PeerRating {
  raterId: string
  ratedId: string
  criteria: string
  score: number
  comment?: string
  date: string
}

export interface GroupArtifact {
  id: string
  title: string
  type: 'document' | 'presentation' | 'video' | 'model' | 'website' | 'other'
  url: string
  description: string
  contributors: string[]
  createdAt: string
  version: number
}

// Assessment and Evaluation
export interface AssessmentPlan {
  formativeAssessments: Assessment[]
  summativeAssessments: Assessment[]
  peerAssessments: Assessment[]
  selfReflections: Assessment[]
  portfolioRequirements: PortfolioItem[]
  gradingPolicy: GradingPolicy
}

export interface Assessment {
  id: string
  title: string
  type: 'formative' | 'summative' | 'peer' | 'self'
  format: 'rubric' | 'checklist' | 'quiz' | 'essay' | 'presentation' | 'portfolio'
  description: string
  criteria: AssessmentCriterion[]
  weight: number
  dueDate?: string
  instructions: string[]
}

export interface AssessmentCriterion {
  id: string
  name: string
  description: string
  levels: PerformanceLevel[]
  weight: number
}

export interface PerformanceLevel {
  level: number
  name: string
  description: string
  indicators: string[]
  score: number
}

export interface Rubric {
  id: string
  title: string
  description: string
  criteria: AssessmentCriterion[]
  scaleLevels: number
  scaleLabels: string[]
  applicableActivities: string[]
  autoGenerated: boolean
}

export interface PortfolioItem {
  id: string
  title: string
  description: string
  type: 'reflection' | 'artifact' | 'evidence' | 'growth_documentation'
  required: boolean
  dueDate?: string
  examples: string[]
}

export interface GradingPolicy {
  weightDistribution: Record<string, number>
  passingGrade: number
  extraCreditAllowed: boolean
  lateSubmissionPolicy: string
  revisionPolicy: string
}

// Resources and Materials
export interface Resource {
  id: string
  title: string
  type: 'article' | 'video' | 'book' | 'website' | 'tool' | 'expert' | 'location'
  url?: string
  description: string
  subjects: string[]
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  duration?: number
  cost?: number
  accessibility: string[]
  tags: string[]
  rating?: number
  reviews: ResourceReview[]
}

export interface ResourceReview {
  userId: string
  rating: number
  comment: string
  date: string
  helpful: number
}

// AI Insights and Analytics
export interface AIInsight {
  id: string
  type: 'recommendation' | 'prediction' | 'warning' | 'optimization'
  title: string
  description: string
  confidence: number // 0-1
  impact: 'low' | 'medium' | 'high'
  actionable: boolean
  suggestions: string[]
  dataPoints: string[]
  generatedAt: string
}

export interface ProjectHealthMetrics {
  overallHealth: number // 0-100
  engagement: EngagementMetrics
  progress: ProgressMetrics
  collaboration: CollaborationHealth
  learning: LearningMetrics
  lastUpdated: string
}

export interface EngagementMetrics {
  averageParticipation: number
  activeStudents: number
  totalStudents: number
  lowEngagementAlerts: string[]
  peakActivityTimes: string[]
}

export interface ProgressMetrics {
  onTimeCompletion: number
  milestoneDelay: number
  qualityScore: number
  effortDistribution: Record<string, number>
}

export interface CollaborationHealth {
  teamworkScore: number
  communicationFrequency: number
  conflictLevel: number
  leadershipDistribution: number
}

export interface LearningMetrics {
  objectiveAchievement: Record<string, number>
  skillDevelopment: Record<string, number>
  knowledgeRetention: number
  transferability: number
}

// Context and Driving Questions
export interface ProjectContext {
  id: string
  title: string
  description: string
  realWorldConnection: string
  stakeholders: string[]
  location: 'local' | 'national' | 'global' | 'virtual'
  urgency: 'low' | 'medium' | 'high'
  complexity: 'simple' | 'moderate' | 'complex'
  tags: string[]
  examples: string[]
}

export interface DrivingQuestion {
  question: string
  qualityScore: number
  characteristics: QuestionCharacteristic[]
  improvements: string[]
  studentAppeal: number
  feasibility: number
}

export interface QuestionCharacteristic {
  name: string
  present: boolean
  importance: number
  description: string
}

// Helper Types
export interface Holiday {
  date: string
  name: string
  affectsSchedule: boolean
}

// Wizard and UI Types
export interface WizardStep {
  id: string
  title: string
  description: string
  component: string
  validation: ValidationRule[]
  completed: boolean
  optional: boolean
}

export interface ProjectTemplate {
  id: string
  title: string
  description: string
  subjects: string[]
  grades: number[]
  duration: number
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  template: Partial<PBLProject>
  popularity: number
  rating: number
  author: string
  category: 'stem' | 'humanities' | 'interdisciplinary' | 'social-science' | 'arts' | 'environmental'
  tags: string[]
  icon: string
  previewImage?: string
}

// 模板分类接口
export interface TemplateCategory {
  id: string
  name: string
  description: string
  icon: string
  templates: ProjectTemplate[]
}

// 模板选择器状态
export interface TemplateSelector {
  selectedCategory?: string
  selectedTemplate?: string
  searchQuery: string
  filteredTemplates: ProjectTemplate[]
}