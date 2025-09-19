// 基础类型定义
export interface BaseEntity {
  id: string
  createdAt: string
  updatedAt: string
}

// API 响应类型
export interface ApiResponse<T = any> {
  success: boolean
  data: T
  message: string
  code: number
}

export interface PaginationParams {
  page: number
  pageSize: number
  total?: number
}

export interface ListResponse<T> {
  items: T[]
  pagination: PaginationParams
}

// 用户相关类型
export interface User extends BaseEntity {
  username: string
  email: string
  avatar?: string
  role: UserRole
  status: UserStatus
  profile: UserProfile
}

export interface UserProfile {
  firstName: string
  lastName: string
  phone?: string
  address?: string
  bio?: string
}

export enum UserRole {
  ADMIN = 'admin',
  TEACHER = 'teacher',
  STUDENT = 'student',
}

export enum UserStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  SUSPENDED = 'suspended',
}

// 认证相关类型
export interface LoginCredentials {
  email: string
  password: string
  remember?: boolean
}

export interface AuthTokens {
  accessToken: string
  refreshToken: string
  expiresIn: number
}

// 课程相关类型
export interface Course extends BaseEntity {
  title: string
  description: string
  thumbnail?: string
  teacherId: string
  teacher: User
  category: string
  level: CourseLevel
  status: CourseStatus
  price: number
  duration: number // 分钟
  studentsCount: number
  rating: number
  tags: string[]
}

export enum CourseLevel {
  BEGINNER = 'beginner',
  INTERMEDIATE = 'intermediate',
  ADVANCED = 'advanced',
}

export enum CourseStatus {
  DRAFT = 'draft',
  PUBLISHED = 'published',
  ARCHIVED = 'archived',
}

// 学习相关类型
export interface Enrollment extends BaseEntity {
  studentId: string
  courseId: string
  student: User
  course: Course
  progress: number // 0-100
  status: EnrollmentStatus
  startDate: string
  completedDate?: string
}

export enum EnrollmentStatus {
  ACTIVE = 'active',
  COMPLETED = 'completed',
  DROPPED = 'dropped',
}

// 通用组件属性
export interface ComponentProps {
  className?: string
  children?: React.ReactNode
}

// 表单相关类型
export interface FormFieldError {
  field: string
  message: string
}

export interface FormState<T = any> {
  values: T
  errors: FormFieldError[]
  isSubmitting: boolean
  isValid: boolean
}

// 路由相关类型
export interface RouteConfig {
  path: string
  component: React.ComponentType
  exact?: boolean
  title: string
  requireAuth?: boolean
  roles?: UserRole[]
}

// 主题相关类型
export interface ThemeConfig {
  primaryColor: string
  mode: 'light' | 'dark'
  borderRadius: number
}

// 通知相关类型
export interface NotificationConfig {
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message?: string
  duration?: number
}

// 表格相关类型
export interface TableColumn<T = any> {
  key: string
  title: string
  dataIndex: keyof T
  width?: number
  sortable?: boolean
  filterable?: boolean
  render?: (value: any, record: T, index: number) => React.ReactNode
}

export interface TableProps<T = any> {
  columns: TableColumn<T>[]
  dataSource: T[]
  loading?: boolean
  pagination?: PaginationParams
  onChange?: (pagination: PaginationParams, filters: any, sorter: any) => void
}

// 文件上传相关类型
export interface FileUploadConfig {
  accept: string
  maxSize: number // bytes
  multiple?: boolean
  onSuccess?: (file: File, response: any) => void
  onError?: (file: File, error: any) => void
}

// 搜索相关类型
export interface SearchParams {
  query: string
  filters: Record<string, any>
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

// 统计数据类型
export interface DashboardStats {
  totalUsers: number
  totalCourses: number
  totalEnrollments: number
  revenue: number
}

// 图表数据类型
export interface ChartDataPoint {
  label: string
  value: number
  color?: string
}

// 导出相关类型
export interface ExportConfig {
  format: 'csv' | 'excel' | 'pdf'
  filename: string
  data: any[]
}

// 权限相关类型
export interface Permission {
  action: string
  resource: string
}

export interface RolePermissions {
  role: UserRole
  permissions: Permission[]
}

// 配置相关类型
export interface AppConfig {
  apiBaseUrl: string
  apiTimeout: number
  appName: string
  version: string
  environment: 'development' | 'staging' | 'production'
}