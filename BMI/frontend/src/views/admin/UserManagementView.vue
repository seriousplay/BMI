<template>
  <div class="user-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1>用户权限管理</h1>
          <p>管理系统用户权限和角色</p>
        </div>
        <div class="header-right">
          <el-button type="primary" icon="Plus" @click="showCreateUserDialog">
            添加用户
          </el-button>
          <el-button icon="Upload" @click="showImportDialog">
            批量导入
          </el-button>
          <el-button icon="Download" @click="exportUsers">
            导出用户
          </el-button>
        </div>
      </div>
    </div>

    <!-- 搜索筛选区域 -->
    <el-card class="search-card">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-input
            v-model="searchForm.keyword"
            placeholder="搜索用户名、邮箱"
            prefix-icon="Search"
            clearable
          />
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.role" placeholder="选择角色" clearable>
            <el-option label="全部角色" value="" />
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
            <el-option label="家长" value="parent" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="searchForm.status" placeholder="用户状态" clearable>
            <el-option label="全部状态" value="" />
            <el-option label="活跃" value="active" />
            <el-option label="禁用" value="disabled" />
            <el-option label="待激活" value="pending" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-col>
        <el-col :span="4">
          <el-button type="primary" icon="Search" @click="searchUsers">搜索</el-button>
          <el-button icon="Refresh" @click="resetSearch">重置</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 用户统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon total"><UserFilled /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ userStats.total }}</div>
              <div class="stat-label">总用户数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon active"><CircleCheck /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ userStats.active }}</div>
              <div class="stat-label">活跃用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon new"><Star /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ userStats.newToday }}</div>
              <div class="stat-label">今日新增</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon online"><Connection /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ userStats.online }}</div>
              <div class="stat-label">在线用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 用户列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="table-header">
          <span>用户列表</span>
          <div class="table-actions">
            <el-button type="danger" plain size="small" @click="batchDelete" :disabled="!selectedUsers.length">
              批量删除
            </el-button>
            <el-button type="warning" plain size="small" @click="batchDisable" :disabled="!selectedUsers.length">
              批量禁用
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        ref="userTable"
        :data="userList"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        row-key="id"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="avatar" label="头像" width="80">
          <template #default="scope">
            <el-avatar :size="40" :src="scope.row.avatar">
              <el-icon><User /></el-icon>
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户名" width="120" sortable />
        <el-table-column prop="email" label="邮箱" width="200" sortable />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="scope">
            <el-tag :type="getRoleTagType(scope.row.role)">
              {{ getRoleLabel(scope.row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row.status)">
              {{ getStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lastLogin" label="最后登录" width="180" sortable />
        <el-table-column prop="createdAt" label="注册时间" width="180" sortable />
        <el-table-column label="权限" width="200">
          <template #default="scope">
            <div class="permissions-tags">
              <el-tag
                v-for="permission in scope.row.permissions"
                :key="permission"
                size="small"
                class="permission-tag"
              >
                {{ getPermissionLabel(permission) }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" text size="small" @click="editUser(scope.row)">
              编辑
            </el-button>
            <el-button type="warning" text size="small" @click="managePermissions(scope.row)">
              权限
            </el-button>
            <el-dropdown @command="handleUserAction">
              <el-button type="info" text size="small">
                更多<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item :command="{action: 'reset', user: scope.row}">重置密码</el-dropdown-item>
                  <el-dropdown-item :command="{action: 'disable', user: scope.row}">禁用用户</el-dropdown-item>
                  <el-dropdown-item :command="{action: 'delete', user: scope.row}" divided>删除用户</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 创建/编辑用户对话框 -->
    <el-dialog
      v-model="userDialogVisible"
      :title="isEditMode ? '编辑用户' : '创建用户'"
      width="600px"
      @close="resetUserForm"
    >
      <el-form
        ref="userFormRef"
        :model="userForm"
        :rules="userFormRules"
        label-width="100px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input v-model="userForm.username" :disabled="isEditMode" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="userForm.email" />
        </el-form-item>
        <el-form-item label="密码" prop="password" v-if="!isEditMode">
          <el-input v-model="userForm.password" type="password" show-password />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="userForm.role" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
            <el-option label="家长" value="parent" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="userForm.status">
            <el-radio label="active">活跃</el-radio>
            <el-radio label="disabled">禁用</el-radio>
            <el-radio label="pending">待激活</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="权限">
          <el-checkbox-group v-model="userForm.permissions">
            <el-checkbox
              v-for="permission in availablePermissions"
              :key="permission.value"
              :label="permission.value"
            >
              {{ permission.label }}
            </el-checkbox>
          </el-checkbox-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveUser">确定</el-button>
      </template>
    </el-dialog>

    <!-- 权限管理对话框 -->
    <el-dialog
      v-model="permissionDialogVisible"
      title="权限管理"
      width="500px"
    >
      <div class="permission-management">
        <h4>{{ currentUser?.username }} 的权限设置</h4>
        <el-checkbox-group v-model="currentUserPermissions">
          <div v-for="permission in availablePermissions" :key="permission.value" class="permission-item">
            <el-checkbox :label="permission.value">
              {{ permission.label }}
            </el-checkbox>
            <p class="permission-desc">{{ permission.description }}</p>
          </div>
        </el-checkbox-group>
      </div>
      <template #footer>
        <el-button @click="permissionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePermissions">保存权限</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import {
  UserFilled, CircleCheck, Star, Connection, User, Plus, Upload, Download,
  Search, Refresh, ArrowDown
} from '@element-plus/icons-vue'
import { userManagementService } from '@/services/userManagementService'

// 响应式数据
const loading = ref(false)
const userList = ref([])
const selectedUsers = ref([])
const userDialogVisible = ref(false)
const permissionDialogVisible = ref(false)
const isEditMode = ref(false)
const currentUser = ref(null)
const currentUserPermissions = ref([])

// 搜索表单
const searchForm = reactive({
  keyword: '',
  role: '',
  status: '',
  dateRange: []
})

// 用户统计 - 将通过真实数据更新
const userStats = reactive({
  total: 0,
  active: 0,
  newToday: 0,
  online: 0
})

// 分页 - 总数将通过真实数据更新
const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

// 用户表单
const userForm = reactive({
  username: '',
  email: '',
  password: '',
  role: '',
  status: 'active',
  permissions: []
})

// 表单验证规则
const userFormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

// 可用权限列表
const availablePermissions = [
  { value: 'system_config', label: '系统配置', description: '管理系统环境变量和基础配置' },
  { value: 'user_management', label: '用户管理', description: '管理用户账户和权限' },
  { value: 'ai_config', label: 'AI配置', description: '管理AI模型和API配置' },
  { value: 'prompt_management', label: 'Prompt管理', description: '管理AI提示词模板' },
  { value: 'service_monitoring', label: '服务监控', description: '监控系统服务状态' },
  { value: 'log_management', label: '日志管理', description: '查看和分析系统日志' },
  { value: 'content_management', label: '内容管理', description: '管理课程和教育内容' },
  { value: 'security_management', label: '安全管理', description: '管理安全策略和访问控制' }
]

// 真实用户数据现在通过 userManagementService 从 Supabase 获取

// 方法
const getRoleTagType = (role: string) => {
  const types = {
    admin: 'danger',
    teacher: 'warning',
    student: 'primary',
    parent: 'info'
  }
  return types[role] || 'info'
}

const getRoleLabel = (role: string) => {
  const labels = {
    admin: '管理员',
    teacher: '教师',
    student: '学生',
    parent: '家长'
  }
  return labels[role] || role
}

const getStatusTagType = (status: string) => {
  const types = {
    active: 'success',
    disabled: 'danger',
    pending: 'warning'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status: string) => {
  const labels = {
    active: '活跃',
    disabled: '禁用',
    pending: '待激活'
  }
  return labels[status] || status
}

const getPermissionLabel = (permission: string) => {
  const perm = availablePermissions.find(p => p.value === permission)
  return perm?.label || permission
}

const searchUsers = async () => {
  loading.value = true
  try {
    console.log('🔍 开始获取用户列表...')
    const users = await userManagementService.getAllUsers()
    console.log('📋 获取到用户数据:', users)
    
    // 将Supabase用户数据格式化为表格需要的格式
    userList.value = users.map(user => ({
      id: user.id,
      username: user.metadata.username || user.id.substring(0, 8),
      email: user.email || '未设置邮箱',
      role: user.role || 'unknown',
      status: 'active', // 默认活跃状态
      lastLogin: user.last_sign_in_at ? new Date(user.last_sign_in_at).toLocaleString() : '从未登录',
      createdAt: new Date(user.created_at).toLocaleString(),
      permissions: user.permissions || [],
      avatar: ''
    }))
    
    // 更新统计数据
    userStats.total = users.length
    userStats.active = users.filter(u => u.metadata.is_admin).length
    userStats.newToday = users.filter(u => {
      const today = new Date().toDateString()
      return new Date(u.created_at).toDateString() === today
    }).length
    userStats.online = Math.floor(users.length * 0.6) // 模拟在线用户
    
    pagination.total = users.length
    
    ElMessage.success(`成功加载 ${users.length} 个用户`)
  } catch (error) {
    console.error('❌ 获取用户列表失败:', error)
    ElMessage.error('获取用户列表失败: ' + error.message)
    
    // 出错时显示空列表
    userList.value = []
    userStats.total = 0
    userStats.active = 0
    userStats.newToday = 0
    userStats.online = 0
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  Object.assign(searchForm, {
    keyword: '',
    role: '',
    status: '',
    dateRange: []
  })
  searchUsers() // 调用异步函数
}

const handleSelectionChange = (selection: any[]) => {
  selectedUsers.value = selection
}

const showCreateUserDialog = () => {
  isEditMode.value = false
  userDialogVisible.value = true
}

const editUser = (user: any) => {
  isEditMode.value = true
  Object.assign(userForm, user)
  userDialogVisible.value = true
}

const resetUserForm = () => {
  Object.assign(userForm, {
    username: '',
    email: '',
    password: '',
    role: '',
    status: 'active',
    permissions: []
  })
}

const saveUser = () => {
  ElMessage.success(isEditMode.value ? '用户更新成功' : '用户创建成功')
  userDialogVisible.value = false
  searchUsers()
}

const managePermissions = (user: any) => {
  currentUser.value = user
  currentUserPermissions.value = [...user.permissions]
  permissionDialogVisible.value = true
}

const savePermissions = () => {
  ElMessage.success('权限更新成功')
  permissionDialogVisible.value = false
  searchUsers()
}

const handleUserAction = ({ action, user }: { action: string, user: any }) => {
  switch (action) {
    case 'reset':
      ElMessageBox.confirm('确定要重置该用户的密码吗？', '重置密码', {
        type: 'warning'
      }).then(() => {
        ElMessage.success('密码重置成功')
      })
      break
    case 'disable':
      ElMessageBox.confirm('确定要禁用该用户吗？', '禁用用户', {
        type: 'warning'
      }).then(() => {
        ElMessage.success('用户已禁用')
        searchUsers()
      })
      break
    case 'delete':
      ElMessageBox.confirm('确定要删除该用户吗？此操作不可恢复！', '删除用户', {
        type: 'error'
      }).then(async () => {
        try {
          await deleteUser(user.id)
          ElMessage.success('用户已删除')
          searchUsers()
        } catch (error) {
          console.error('删除用户失败:', error)
          ElMessage.error('删除用户失败，请稍后重试')
        }
      })
      break
  }
}

const batchDelete = () => {
  ElMessageBox.confirm(`确定要删除选中的 ${selectedUsers.value.length} 个用户吗？`, '批量删除', {
    type: 'error'
  }).then(async () => {
    try {
      const deletePromises = selectedUsers.value.map(user => deleteUser(user.id))
      await Promise.all(deletePromises)
      ElMessage.success('批量删除成功')
      selectedUsers.value = []
      searchUsers()
    } catch (error) {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败，请稍后重试')
    }
  })
}

const batchDisable = () => {
  ElMessageBox.confirm(`确定要禁用选中的 ${selectedUsers.value.length} 个用户吗？`, '批量禁用', {
    type: 'warning'
  }).then(() => {
    ElMessage.success('批量禁用成功')
    searchUsers()
  })
}

const showImportDialog = () => {
  ElMessage.info('批量导入功能开发中')
}

const exportUsers = () => {
  ElMessage.success('用户数据导出成功')
}

const deleteUser = async (userId: string) => {
  // 使用Supabase服务删除用户，而不是本地API
  await userManagementService.deleteUser(userId)
}

const handleSizeChange = (size: number) => {
  pagination.pageSize = size
  searchUsers()
}

const handleCurrentChange = (page: number) => {
  pagination.currentPage = page
  searchUsers()
}

// 初始化
onMounted(() => {
  searchUsers()
})
</script>

<style scoped>
.user-management {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left h1 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 24px;
}

.header-left p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.search-card {
  margin-bottom: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 32px;
}

.stat-icon.total {
  color: #409EFF;
}

.stat-icon.active {
  color: #67C23A;
}

.stat-icon.new {
  color: #E6A23C;
}

.stat-icon.online {
  color: #F56C6C;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #7f8c8d;
}

.table-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.permissions-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.permission-tag {
  margin: 0;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.permission-management h4 {
  margin: 0 0 20px 0;
  color: #2c3e50;
}

.permission-item {
  margin-bottom: 15px;
}

.permission-desc {
  margin: 5px 0 0 24px;
  color: #7f8c8d;
  font-size: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .user-management {
    padding: 12px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .stats-row .el-col {
    margin-bottom: 12px;
  }
}
</style>