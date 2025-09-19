<template>
  <div class="personalization-settings">
    <el-form :model="form" label-width="120px" size="default">
      <el-form-item label="界面语言">
        <el-select v-model="form.language" @change="updateLanguage">
          <el-option label="简体中文" value="zh-CN" />
          <el-option label="English" value="en-US" />
          <el-option label="日本語" value="ja-JP" />
        </el-select>
      </el-form-item>

      <el-form-item label="难度适配">
        <el-radio-group v-model="form.difficulty" @change="updateDifficulty">
          <el-radio label="adaptive">自适应</el-radio>
          <el-radio label="fixed">固定难度</el-radio>
          <el-radio label="progressive">渐进式</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="学习节奏">
        <el-slider
          v-model="form.pace"
          :min="1"
          :max="5"
          :marks="paceMarks"
          @change="updatePace"
          show-tooltip
        />
      </el-form-item>

      <el-form-item label="反馈频率">
        <el-select v-model="form.feedbackFrequency" @change="updateFeedbackFrequency">
          <el-option label="实时反馈" value="realtime" />
          <el-option label="定期反馈" value="regular" />
          <el-option label="按需反馈" value="ondemand" />
        </el-select>
      </el-form-item>

      <el-form-item label="通知设置">
        <el-switch
          v-model="form.notificationEnabled"
          @change="updateNotificationSettings"
        />
        <span class="setting-note">开启后将接收学习提醒和建议</span>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'

// Props and Emits
const props = defineProps<{
  preferences: any
  learningStyle: any
  goals: any[]
}>()

const emit = defineEmits<{
  'update-preferences': [preferences: any]
  'update-learning-style': [style: any]
  'update-goals': [goals: any[]]
}>()

// Form data
const form = reactive({
  language: props.preferences?.language || 'zh-CN',
  difficulty: props.preferences?.difficulty || 'adaptive',
  pace: props.preferences?.pace || 3,
  feedbackFrequency: props.preferences?.feedback_frequency || 'regular',
  notificationEnabled: props.preferences?.notification_enabled || true
})

const paceMarks = {
  1: '很慢',
  2: '较慢',
  3: '适中',
  4: '较快',
  5: '很快'
}

// Methods
const updateLanguage = () => {
  emit('update-preferences', { ...props.preferences, language: form.language })
}

const updateDifficulty = () => {
  emit('update-preferences', { ...props.preferences, difficulty: form.difficulty })
}

const updatePace = () => {
  emit('update-preferences', { ...props.preferences, pace: form.pace })
}

const updateFeedbackFrequency = () => {
  emit('update-preferences', { ...props.preferences, feedback_frequency: form.feedbackFrequency })
}

const updateNotificationSettings = () => {
  emit('update-preferences', { ...props.preferences, notification_enabled: form.notificationEnabled })
}
</script>

<style scoped>
.personalization-settings {
  padding: 16px;
}

.setting-note {
  margin-left: 12px;
  font-size: 12px;
  color: #666;
}
</style>