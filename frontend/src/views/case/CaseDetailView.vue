<template>
  <div class="case-detail-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>{{ testCase?.name ?? '用例详情' }}</strong>
            <span>{{ testCase ? getCaseTypeLabel(testCase.case_type) : '加载用例步骤配置' }}</span>
          </div>
          <el-button :icon="ArrowLeft" @click="router.push('/cases')">返回列表</el-button>
        </div>
      </template>

      <el-descriptions v-if="testCase" :column="3" border class="detail-summary">
        <el-descriptions-item label="用例类型">
          <el-tag :type="caseTypeMeta[testCase.case_type].type">
            {{ caseTypeMeta[testCase.case_type].label }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="getPriorityType(testCase.priority)">{{ testCase.priority }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusMeta[testCase.status].type">
            {{ statusMeta[testCase.status].label }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="标签">
          {{ testCase.tags.length > 0 ? testCase.tags.join('、') : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(testCase.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="更新时间">
          {{ formatDateTime(testCase.updated_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="描述">
          {{ testCase.description || '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>步骤编辑</strong>
            <span>配置 API 请求和断言 JSON</span>
          </div>
          <el-button type="primary" :icon="Plus" @click="openStepDialog()">新增步骤</el-button>
        </div>
      </template>

      <el-table v-loading="stepLoading" :data="steps" stripe>
        <el-table-column prop="step_order" label="顺序" width="90" />
        <el-table-column prop="name" label="步骤名称" min-width="190" show-overflow-tooltip />
        <el-table-column prop="step_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.step_type === 'api' ? 'success' : 'info'">
              {{ getStepTypeLabel(row.step_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="请求" min-width="260" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="step-summary">{{ getStepSummary(row) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" min-width="170">
          <template #default="{ row }">
            {{ formatDateTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140">
          <template #default="{ row }">
            <el-button link type="primary" @click="openStepDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="deleteStep(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="stepDialogVisible"
      :title="editingStep ? '编辑步骤' : '新增步骤'"
      width="760px"
      class="step-dialog"
    >
      <el-form ref="stepFormRef" :model="stepForm" :rules="stepRules" label-position="top">
        <div class="case-form-grid">
          <el-form-item label="步骤名称" prop="name">
            <el-input v-model="stepForm.name" maxlength="255" placeholder="例如：请求登录接口" />
          </el-form-item>
          <el-form-item label="步骤类型" prop="step_type">
            <el-select v-model="stepForm.step_type" class="full-width">
              <el-option v-for="option in stepTypeOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
          <el-form-item label="顺序" prop="step_order">
            <el-input-number v-model="stepForm.step_order" :min="1" class="full-width" />
          </el-form-item>
        </div>

        <div v-if="stepForm.step_type === 'api'" class="api-step-grid">
          <el-form-item label="请求方法">
            <el-select v-model="apiDraft.method" class="full-width">
              <el-option
                v-for="method in httpMethods"
                :key="method"
                :label="method"
                :value="method"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="请求路径">
            <el-input v-model="apiDraft.url" placeholder="/api/auth/login" />
          </el-form-item>
        </div>

        <el-tabs v-model="activeEditorTab" class="json-tabs">
          <el-tab-pane label="配置 JSON" name="config">
            <el-input
              v-model="configText"
              type="textarea"
              :rows="12"
              class="json-editor"
              spellcheck="false"
            />
          </el-tab-pane>
          <el-tab-pane label="断言 JSON" name="assertion">
            <el-input
              v-model="assertionText"
              type="textarea"
              :rows="12"
              class="json-editor"
              spellcheck="false"
            />
          </el-tab-pane>
        </el-tabs>

        <el-alert
          v-if="jsonError"
          :title="jsonError"
          type="error"
          show-icon
          :closable="false"
          class="json-error"
        />
      </el-form>
      <template #footer>
        <el-button @click="stepDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="stepSaving" @click="submitStep">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import {
  createTestCaseStepApi,
  deleteTestCaseStepApi,
  getTestCaseApi,
  listTestCaseStepsApi,
  updateTestCaseStepApi,
} from '@/api/projects'
import type {
  CasePriority,
  CaseStatus,
  CaseType,
  StepType,
  TestCase,
  TestCaseStep,
  TestCaseStepPayload,
} from '@/types/project'

type TagType = TagProps['type']
type EditorTab = 'config' | 'assertion'

const route = useRoute()
const router = useRouter()
const projectId = route.params.projectId as string
const caseId = route.params.caseId as string

const caseTypeMeta: Record<CaseType, { label: string; type: TagType }> = {
  api: { label: '接口', type: 'success' },
  ui: { label: 'UI', type: 'warning' },
  mixed: { label: '混合', type: 'primary' },
}

const statusMeta: Record<CaseStatus, { label: string; type: TagType }> = {
  draft: { label: '草稿', type: 'info' },
  active: { label: '启用', type: 'success' },
  disabled: { label: '停用', type: 'danger' },
}

const stepTypeOptions: Array<{ label: string; value: StepType }> = [
  { label: 'API', value: 'api' },
  { label: 'UI', value: 'ui' },
  { label: '等待', value: 'wait' },
  { label: '脚本', value: 'script' },
]

const httpMethods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']

const testCase = ref<TestCase | null>(null)
const steps = ref<TestCaseStep[]>([])
const stepLoading = ref(false)
const stepSaving = ref(false)
const stepDialogVisible = ref(false)
const editingStep = ref<TestCaseStep | null>(null)
const stepFormRef = ref<FormInstance>()
const configText = ref('')
const assertionText = ref('')
const jsonError = ref('')
const activeEditorTab = ref<EditorTab>('config')

const stepForm = reactive({
  name: '',
  step_type: 'api' as StepType,
  step_order: 1,
})

const apiDraft = reactive({
  method: 'POST',
  url: '',
})

const stepRules: FormRules<typeof stepForm> = {
  name: [{ required: true, message: '请输入步骤名称', trigger: 'blur' }],
  step_type: [{ required: true, message: '请选择步骤类型', trigger: 'change' }],
  step_order: [{ required: true, message: '请输入步骤顺序', trigger: 'change' }],
}

const nextStepOrder = computed(() => steps.value.length + 1)

watch(
  () => [apiDraft.method, apiDraft.url],
  () => {
    if (stepDialogVisible.value && stepForm.step_type === 'api') {
      updateConfigTextFromApiDraft()
    }
  },
)

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function getCaseTypeLabel(type: CaseType) {
  return caseTypeMeta[type].label
}

function getPriorityType(priority: CasePriority): TagType {
  if (priority === 'P0') return 'danger'
  if (priority === 'P1') return 'warning'
  return 'info'
}

function getStepTypeLabel(type: StepType) {
  return stepTypeOptions.find((option) => option.value === type)?.label ?? type
}

function getStepSummary(step: TestCaseStep) {
  const method = typeof step.config.method === 'string' ? step.config.method : ''
  const url = typeof step.config.url === 'string' ? step.config.url : ''
  return method || url ? `${method} ${url}`.trim() : '-'
}

function getErrorMessage(error: unknown, fallback: string) {
  if (
    typeof error === 'object' &&
    error !== null &&
    'response' in error &&
    typeof error.response === 'object' &&
    error.response !== null &&
    'data' in error.response &&
    typeof error.response.data === 'object' &&
    error.response.data !== null &&
    'message' in error.response.data &&
    typeof error.response.data.message === 'string'
  ) {
    return error.response.data.message
  }
  return fallback
}

function stringifyJson(value: Record<string, unknown>) {
  return JSON.stringify(value, null, 2)
}

function parseJsonObject(value: string, label: string) {
  try {
    const parsed = JSON.parse(value || '{}')
    if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
      throw new Error(`${label} 必须是 JSON 对象`)
    }
    return parsed as Record<string, unknown>
  } catch (error) {
    if (error instanceof Error) {
      throw new Error(`${label} 格式错误：${error.message}`)
    }
    throw new Error(`${label} 格式错误`)
  }
}

function updateConfigTextFromApiDraft() {
  let config: Record<string, unknown>
  try {
    config = parseJsonObject(configText.value, '配置 JSON')
  } catch {
    return
  }
  config.method = apiDraft.method
  config.url = apiDraft.url
  configText.value = stringifyJson(config)
}

function syncApiDraftFromConfig(config: Record<string, unknown>) {
  apiDraft.method = typeof config.method === 'string' ? config.method : 'POST'
  apiDraft.url = typeof config.url === 'string' ? config.url : ''
}

async function fetchCase() {
  const response = await getTestCaseApi(projectId, caseId)
  testCase.value = response.data.data
}

async function fetchSteps() {
  stepLoading.value = true
  try {
    const response = await listTestCaseStepsApi(projectId, caseId)
    steps.value = response.data.data
  } finally {
    stepLoading.value = false
  }
}

function resetStepForm() {
  stepForm.name = ''
  stepForm.step_type = 'api'
  stepForm.step_order = nextStepOrder.value
  configText.value = stringifyJson({
    method: 'POST',
    url: '',
    headers: {
      'Content-Type': 'application/json',
    },
    query: {},
    body: {},
  })
  assertionText.value = stringifyJson({
    status_code: 200,
  })
  syncApiDraftFromConfig(parseJsonObject(configText.value, '配置 JSON'))
  jsonError.value = ''
  activeEditorTab.value = 'config'
  editingStep.value = null
  stepFormRef.value?.clearValidate()
}

function openStepDialog(step?: TestCaseStep) {
  resetStepForm()
  if (step) {
    editingStep.value = step
    stepForm.name = step.name
    stepForm.step_type = step.step_type
    stepForm.step_order = step.step_order
    configText.value = stringifyJson(step.config)
    assertionText.value = stringifyJson(step.assertion)
    syncApiDraftFromConfig(step.config)
  }
  stepDialogVisible.value = true
}

async function submitStep() {
  if (!stepFormRef.value) {
    return
  }

  const valid = await stepFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  jsonError.value = ''
  let config: Record<string, unknown>
  let assertion: Record<string, unknown>
  try {
    config = parseJsonObject(configText.value, '配置 JSON')
    assertion = parseJsonObject(assertionText.value, '断言 JSON')
  } catch (error) {
    jsonError.value = error instanceof Error ? error.message : 'JSON 格式错误'
    return
  }

  const payload: TestCaseStepPayload = {
    name: stepForm.name,
    step_type: stepForm.step_type,
    step_order: stepForm.step_order,
    config,
    assertion,
  }

  stepSaving.value = true
  try {
    if (editingStep.value) {
      await updateTestCaseStepApi(projectId, caseId, editingStep.value.id, payload)
      ElMessage.success('步骤已更新')
    } else {
      await createTestCaseStepApi(projectId, caseId, payload)
      ElMessage.success('步骤已创建')
    }
    stepDialogVisible.value = false
    await fetchSteps()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存步骤失败'))
  } finally {
    stepSaving.value = false
  }
}

async function deleteStep(step: TestCaseStep) {
  await ElMessageBox.confirm(`确认删除步骤「${step.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteTestCaseStepApi(projectId, caseId, step.id)
  ElMessage.success('步骤已删除')
  await fetchSteps()
}

onMounted(async () => {
  await fetchCase()
  await fetchSteps()
})
</script>
