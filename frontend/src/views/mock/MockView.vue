<template>
  <div class="mock-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>Mock 接口</strong>
            <span>按项目和环境维护请求路径、方法与启停状态</span>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            :disabled="!selectedProjectId || environments.length === 0"
            @click="openEndpointDialog()"
          >
            新增 Mock
          </el-button>
        </div>
      </template>

      <el-form class="mock-toolbar" label-position="top" @submit.prevent>
        <el-form-item label="所属项目">
          <el-select
            v-model="selectedProjectId"
            class="full-width"
            filterable
            placeholder="请选择项目"
            :loading="projectLoading"
            @change="handleProjectChange"
          >
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="`${project.name}（${project.code}）`"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="环境">
          <el-select
            v-model="query.environment_id"
            class="full-width"
            clearable
            placeholder="全部环境"
            :loading="environmentLoading"
            @change="handleSearch"
          >
            <el-option
              v-for="environment in environments"
              :key="environment.id"
              :label="`${environment.name}（${environment.code}）`"
              :value="environment.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="搜索">
          <el-input
            v-model="query.keyword"
            clearable
            placeholder="名称或路径"
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item label="方法">
          <el-select
            v-model="query.method"
            class="full-width"
            clearable
            placeholder="全部方法"
            @change="handleSearch"
          >
            <el-option v-for="option in methodOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select
            v-model="query.status"
            class="full-width"
            clearable
            placeholder="全部状态"
            @change="handleSearch"
          >
            <el-option
              v-for="option in endpointStatusOptions"
              :key="option.value"
              v-bind="option"
            />
          </el-select>
        </el-form-item>
        <el-form-item class="mock-toolbar-actions">
          <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
          <el-button :icon="Refresh" @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        v-loading="endpointLoading"
        :data="endpoints"
        stripe
        highlight-current-row
        row-key="id"
        :current-row-key="selectedEndpointId"
        @current-change="handleEndpointSelect"
      >
        <el-table-column prop="name" label="名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="method" label="方法" width="96">
          <template #default="{ row }">
            <el-tag :type="getMethodType(row.method)">{{ row.method }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="路径" min-width="220" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="mono-text">{{ row.path }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="environment_id" label="环境" min-width="130">
          <template #default="{ row }">
            {{ getEnvironmentName(row.environment_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getEndpointStatusMeta(row.status).type">
              {{ getEndpointStatusMeta(row.status).label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="selectEndpoint(row)">规则</el-button>
            <el-button link type="primary" @click.stop="openEndpointDialog(row)">编辑</el-button>
            <el-dropdown
              trigger="click"
              @command="(status: string | number | object) => changeEndpointStatus(row, status)"
            >
              <el-button link type="primary" @click.stop>状态</el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    v-for="option in endpointStatusOptions"
                    :key="option.value"
                    :command="option.value"
                    :disabled="row.status === option.value"
                  >
                    {{ option.label }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button link type="danger" @click.stop="deleteEndpoint(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          background
          layout="total, sizes, prev, pager, next"
          :page-sizes="[10, 20, 50]"
          :total="total"
          @current-change="fetchEndpoints"
          @size-change="handlePageSizeChange"
        />
      </div>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>Mock 规则</strong>
            <span>{{
              selectedEndpoint ? selectedEndpoint.name : '选择 Mock 接口后维护场景规则'
            }}</span>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            :disabled="!selectedEndpoint"
            @click="openRuleDialog()"
          >
            新增规则
          </el-button>
        </div>
      </template>

      <el-empty v-if="!selectedEndpoint" description="请选择一个 Mock 接口" />
      <div v-else class="mock-rule-panel">
        <el-descriptions :column="2" border class="detail-summary">
          <el-descriptions-item label="请求">
            <span class="mono-text">{{ selectedEndpoint.method }} {{ selectedEndpoint.path }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="环境">
            {{ getEnvironmentName(selectedEndpoint.environment_id) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            {{ getEndpointStatusMeta(selectedEndpoint.status).label }}
          </el-descriptions-item>
          <el-descriptions-item label="更新时间">
            {{ formatDateTime(selectedEndpoint.updated_at) }}
          </el-descriptions-item>
        </el-descriptions>

        <el-table v-loading="ruleLoading" :data="rules" stripe>
          <el-table-column prop="priority" label="优先级" width="90" />
          <el-table-column prop="name" label="场景" min-width="150" show-overflow-tooltip />
          <el-table-column prop="match_type" label="匹配" width="110">
            <template #default="{ row }">
              {{ getMatchTypeLabel(row.match_type) }}
            </template>
          </el-table-column>
          <el-table-column prop="response_status" label="状态码" width="90" />
          <el-table-column prop="delay_ms" label="延迟" width="90">
            <template #default="{ row }">{{ row.delay_ms }}ms</template>
          </el-table-column>
          <el-table-column prop="enabled" label="启用" width="90">
            <template #default="{ row }">
              <el-tag :type="row.enabled ? 'success' : 'info'">
                {{ row.enabled ? '启用' : '停用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="130">
            <template #default="{ row }">
              <el-button link type="primary" @click="openRuleDialog(row)">编辑</el-button>
              <el-button link type="danger" @click="deleteRule(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <el-dialog
      v-model="endpointDialogVisible"
      :title="editingEndpoint ? '编辑 Mock' : '新增 Mock'"
      width="620px"
    >
      <el-form
        ref="endpointFormRef"
        :model="endpointForm"
        :rules="endpointRules"
        label-position="top"
      >
        <el-form-item label="Mock 名称" prop="name">
          <el-input v-model="endpointForm.name" maxlength="255" placeholder="例如：登录接口 Mock" />
        </el-form-item>
        <el-form-item label="环境" prop="environment_id">
          <el-select
            v-model="endpointForm.environment_id"
            class="full-width"
            placeholder="请选择环境"
          >
            <el-option
              v-for="environment in environments"
              :key="environment.id"
              :label="`${environment.name}（${environment.code}）`"
              :value="environment.id"
            />
          </el-select>
        </el-form-item>
        <div class="mock-endpoint-grid">
          <el-form-item label="方法" prop="method">
            <el-select v-model="endpointForm.method" class="full-width">
              <el-option v-for="option in methodOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态" prop="status">
            <el-select v-model="endpointForm.status" class="full-width">
              <el-option
                v-for="option in endpointStatusOptions"
                :key="option.value"
                v-bind="option"
              />
            </el-select>
          </el-form-item>
        </div>
        <el-form-item label="请求路径" prop="path">
          <el-input
            v-model="endpointForm.path"
            maxlength="255"
            placeholder="例如：/api/auth/login"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="endpointDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="endpointSaving" @click="submitEndpoint">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="ruleDialogVisible"
      :title="editingRule ? '编辑规则' : '新增规则'"
      width="880px"
      destroy-on-close
    >
      <el-form ref="ruleFormRef" :model="ruleForm" :rules="ruleRules" label-position="top">
        <div class="mock-rule-grid">
          <el-form-item label="规则名称" prop="name">
            <el-input v-model="ruleForm.name" maxlength="255" placeholder="例如：登录成功" />
          </el-form-item>
          <el-form-item label="优先级" prop="priority">
            <el-input-number v-model="ruleForm.priority" class="full-width" :min="1" />
          </el-form-item>
          <el-form-item label="匹配方式" prop="match_type">
            <el-select v-model="ruleForm.match_type" class="full-width">
              <el-option v-for="option in matchTypeOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
          <el-form-item label="响应状态码" prop="response_status">
            <el-input-number
              v-model="ruleForm.response_status"
              class="full-width"
              :min="100"
              :max="599"
            />
          </el-form-item>
          <el-form-item label="延迟毫秒" prop="delay_ms">
            <el-input-number v-model="ruleForm.delay_ms" class="full-width" :min="0" :max="60000" />
          </el-form-item>
          <el-form-item label="启用" prop="enabled">
            <el-switch
              v-model="ruleForm.enabled"
              active-text="启用"
              inactive-text="停用"
              inline-prompt
            />
          </el-form-item>
        </div>

        <el-alert
          v-if="jsonError"
          class="json-error"
          type="error"
          :title="jsonError"
          show-icon
          :closable="false"
        />

        <el-tabs v-model="activeEditorTab" class="json-tabs">
          <el-tab-pane label="匹配配置" name="match_config">
            <div ref="matchConfigEditorRef" class="monaco-editor-shell" />
          </el-tab-pane>
          <el-tab-pane label="响应头" name="response_headers">
            <div ref="responseHeadersEditorRef" class="monaco-editor-shell" />
          </el-tab-pane>
          <el-tab-pane label="响应体" name="response_body">
            <div ref="responseBodyEditorRef" class="monaco-editor-shell" />
          </el-tab-pane>
        </el-tabs>
      </el-form>
      <template #footer>
        <el-button @click="closeRuleDialog">取消</el-button>
        <el-button type="primary" :loading="ruleSaving" @click="submitRule">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import type { editor } from 'monaco-editor'
import * as monaco from 'monaco-editor'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'

import {
  createMockEndpointApi,
  createMockRuleApi,
  deleteMockEndpointApi,
  deleteMockRuleApi,
  listEnvironmentsApi,
  listMockEndpointsApi,
  listMockRulesApi,
  listProjectsApi,
  updateMockEndpointApi,
  updateMockEndpointStatusApi,
  updateMockRuleApi,
} from '@/api/projects'
import { useEnvironmentStore } from '@/stores/environment'
import type {
  Environment,
  MockEndpoint,
  MockEndpointPayload,
  MockEndpointStatus,
  MockMethod,
  MockRule,
  MockRuleMatchType,
  MockRulePayload,
  Project,
} from '@/types/project'

type TagType = TagProps['type']
type EditorTab = 'match_config' | 'response_headers' | 'response_body'

const environmentStore = useEnvironmentStore()

const methodOptions: Array<{ label: string; value: MockMethod }> = [
  { label: 'GET', value: 'GET' },
  { label: 'POST', value: 'POST' },
  { label: 'PUT', value: 'PUT' },
  { label: 'PATCH', value: 'PATCH' },
  { label: 'DELETE', value: 'DELETE' },
]

const endpointStatusOptions: Array<{ label: string; value: MockEndpointStatus }> = [
  { label: '启用', value: 'active' },
  { label: '停用', value: 'disabled' },
]

const matchTypeOptions: Array<{ label: string; value: MockRuleMatchType }> = [
  { label: '精确', value: 'exact' },
  { label: '包含', value: 'contains' },
  { label: '正则', value: 'regex' },
  { label: 'JSONPath', value: 'json_path' },
]

const endpointStatusMeta: Record<MockEndpointStatus, { label: string; type: TagType }> = {
  active: { label: '启用', type: 'success' },
  disabled: { label: '停用', type: 'danger' },
}

const methodTagType: Record<MockMethod, TagType> = {
  GET: 'success',
  POST: 'primary',
  PUT: 'warning',
  PATCH: 'warning',
  DELETE: 'danger',
}

const projects = ref<Project[]>([])
const environments = ref<Environment[]>([])
const endpoints = ref<MockEndpoint[]>([])
const rules = ref<MockRule[]>([])
const total = ref(0)
const selectedProjectId = ref(environmentStore.currentProjectId)
const selectedEndpointId = ref('')
const projectLoading = ref(false)
const environmentLoading = ref(false)
const endpointLoading = ref(false)
const ruleLoading = ref(false)
const endpointSaving = ref(false)
const ruleSaving = ref(false)
const endpointDialogVisible = ref(false)
const ruleDialogVisible = ref(false)
const editingEndpoint = ref<MockEndpoint | null>(null)
const editingRule = ref<MockRule | null>(null)
const endpointFormRef = ref<FormInstance>()
const ruleFormRef = ref<FormInstance>()
const activeEditorTab = ref<EditorTab>('match_config')
const jsonError = ref('')
const matchConfigEditorRef = ref<HTMLElement>()
const responseHeadersEditorRef = ref<HTMLElement>()
const responseBodyEditorRef = ref<HTMLElement>()
const matchConfigEditor = ref<editor.IStandaloneCodeEditor>()
const responseHeadersEditor = ref<editor.IStandaloneCodeEditor>()
const responseBodyEditor = ref<editor.IStandaloneCodeEditor>()

const selectedEndpoint = computed(
  () => endpoints.value.find((item) => item.id === selectedEndpointId.value) ?? null,
)

const query = reactive({
  keyword: '',
  environment_id: '',
  method: '' as MockMethod | '',
  status: '' as MockEndpointStatus | '',
  page: 1,
  page_size: 10,
})

const endpointForm = reactive<MockEndpointPayload>({
  environment_id: '',
  name: '',
  method: 'GET',
  path: '',
  status: 'active',
  created_by: null,
})

const ruleForm = reactive<MockRulePayload>({
  name: '',
  priority: 1,
  match_type: 'exact',
  match_config: {},
  response_status: 200,
  response_headers: { 'Content-Type': 'application/json' },
  response_body: {},
  delay_ms: 0,
  enabled: true,
})

const endpointRules: FormRules<MockEndpointPayload> = {
  environment_id: [{ required: true, message: '请选择环境', trigger: 'change' }],
  name: [{ required: true, message: '请输入 Mock 名称', trigger: 'blur' }],
  method: [{ required: true, message: '请选择方法', trigger: 'change' }],
  path: [{ required: true, message: '请输入请求路径', trigger: 'blur' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }],
}

const ruleRules: FormRules<MockRulePayload> = {
  name: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  priority: [{ required: true, message: '请输入优先级', trigger: 'change' }],
  match_type: [{ required: true, message: '请选择匹配方式', trigger: 'change' }],
  response_status: [{ required: true, message: '请输入响应状态码', trigger: 'change' }],
  delay_ms: [{ required: true, message: '请输入延迟毫秒', trigger: 'change' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function formatJson(value: unknown) {
  return JSON.stringify(value, null, 2)
}

function parseJsonObject(value: string, label: string) {
  const parsed = JSON.parse(value)
  if (parsed === null || typeof parsed !== 'object' || Array.isArray(parsed)) {
    throw new Error(`${label} 必须是 JSON 对象`)
  }
  return parsed as Record<string, unknown>
}

function parseJsonValue(value: string, label: string) {
  try {
    return JSON.parse(value)
  } catch (error) {
    throw new Error(`${label} JSON 格式错误：${(error as Error).message}`)
  }
}

function getEndpointStatusMeta(status: MockEndpointStatus) {
  return endpointStatusMeta[status]
}

function getMethodType(method: MockMethod) {
  return methodTagType[method]
}

function getMatchTypeLabel(matchType: MockRuleMatchType) {
  return matchTypeOptions.find((item) => item.value === matchType)?.label ?? matchType
}

function getEnvironmentName(environmentId: string) {
  return environments.value.find((item) => item.id === environmentId)?.name ?? '-'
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

async function fetchProjects() {
  projectLoading.value = true
  try {
    const response = await listProjectsApi({ page: 1, page_size: 100 })
    projects.value = response.data.data.items
    if (!selectedProjectId.value && projects.value.length > 0) {
      selectedProjectId.value = projects.value[0].id
      environmentStore.setCurrentProject(selectedProjectId.value)
    }
  } finally {
    projectLoading.value = false
  }
}

async function fetchEnvironments() {
  if (!selectedProjectId.value) {
    environments.value = []
    return
  }

  environmentLoading.value = true
  try {
    const response = await listEnvironmentsApi(selectedProjectId.value)
    environments.value = response.data.data
  } finally {
    environmentLoading.value = false
  }
}

async function fetchEndpoints() {
  if (!selectedProjectId.value) {
    endpoints.value = []
    rules.value = []
    selectedEndpointId.value = ''
    total.value = 0
    return
  }

  endpointLoading.value = true
  try {
    const response = await listMockEndpointsApi(selectedProjectId.value, {
      keyword: query.keyword || undefined,
      environment_id: query.environment_id || undefined,
      method: query.method,
      status: query.status,
      page: query.page,
      page_size: query.page_size,
    })
    endpoints.value = response.data.data.items
    total.value = response.data.data.total

    const selectedExists = endpoints.value.some((item) => item.id === selectedEndpointId.value)
    if (!selectedExists) {
      selectedEndpointId.value = endpoints.value[0]?.id ?? ''
    }

    if (selectedEndpointId.value) {
      await fetchRules()
    } else {
      rules.value = []
    }
  } finally {
    endpointLoading.value = false
  }
}

async function fetchRules() {
  if (!selectedProjectId.value || !selectedEndpointId.value) {
    rules.value = []
    return
  }

  ruleLoading.value = true
  try {
    const response = await listMockRulesApi(selectedProjectId.value, selectedEndpointId.value)
    rules.value = response.data.data
  } finally {
    ruleLoading.value = false
  }
}

async function refreshAll() {
  await fetchProjects()
  await fetchEnvironments()
  await fetchEndpoints()
}

async function handleProjectChange(projectId: string) {
  selectedProjectId.value = projectId
  environmentStore.setCurrentProject(projectId)
  selectedEndpointId.value = ''
  query.environment_id = ''
  query.page = 1
  await fetchEnvironments()
  await fetchEndpoints()
}

function handleEndpointSelect(endpoint: MockEndpoint | null) {
  if (endpoint) {
    selectEndpoint(endpoint)
  }
}

async function selectEndpoint(endpoint: MockEndpoint) {
  selectedEndpointId.value = endpoint.id
  await fetchRules()
}

function handleSearch() {
  query.page = 1
  fetchEndpoints()
}

function resetSearch() {
  query.keyword = ''
  query.environment_id = ''
  query.method = ''
  query.status = ''
  query.page = 1
  fetchEndpoints()
}

function handlePageSizeChange() {
  query.page = 1
  fetchEndpoints()
}

function resetEndpointForm() {
  endpointForm.environment_id = query.environment_id || environments.value[0]?.id || ''
  endpointForm.name = ''
  endpointForm.method = 'GET'
  endpointForm.path = ''
  endpointForm.status = 'active'
  endpointForm.created_by = null
  editingEndpoint.value = null
  endpointFormRef.value?.clearValidate()
}

function openEndpointDialog(endpoint?: MockEndpoint) {
  resetEndpointForm()
  if (endpoint) {
    editingEndpoint.value = endpoint
    endpointForm.environment_id = endpoint.environment_id
    endpointForm.name = endpoint.name
    endpointForm.method = endpoint.method
    endpointForm.path = endpoint.path
    endpointForm.status = endpoint.status
    endpointForm.created_by = endpoint.created_by
  }
  endpointDialogVisible.value = true
}

async function submitEndpoint() {
  if (!endpointFormRef.value || !selectedProjectId.value) {
    return
  }

  const valid = await endpointFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  endpointSaving.value = true
  try {
    if (editingEndpoint.value) {
      await updateMockEndpointApi(selectedProjectId.value, editingEndpoint.value.id, endpointForm)
      ElMessage.success('Mock 已更新')
    } else {
      const response = await createMockEndpointApi(selectedProjectId.value, endpointForm)
      selectedEndpointId.value = response.data.data.id
      ElMessage.success('Mock 已创建')
    }
    endpointDialogVisible.value = false
    await fetchEndpoints()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存 Mock 失败'))
  } finally {
    endpointSaving.value = false
  }
}

async function changeEndpointStatus(endpoint: MockEndpoint, status: string | number | object) {
  if (!selectedProjectId.value || typeof status !== 'string' || endpoint.status === status) {
    return
  }

  try {
    await updateMockEndpointStatusApi(
      selectedProjectId.value,
      endpoint.id,
      status as MockEndpointStatus,
    )
    ElMessage.success('状态已更新')
    await fetchEndpoints()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '状态更新失败'))
  }
}

async function deleteEndpoint(endpoint: MockEndpoint) {
  if (!selectedProjectId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除 Mock「${endpoint.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteMockEndpointApi(selectedProjectId.value, endpoint.id)
  ElMessage.success('Mock 已删除')
  if (selectedEndpointId.value === endpoint.id) {
    selectedEndpointId.value = ''
  }
  await fetchEndpoints()
}

function resetRuleForm() {
  ruleForm.name = ''
  ruleForm.priority = 1
  ruleForm.match_type = 'exact'
  ruleForm.match_config = {}
  ruleForm.response_status = 200
  ruleForm.response_headers = { 'Content-Type': 'application/json' }
  ruleForm.response_body = {}
  ruleForm.delay_ms = 0
  ruleForm.enabled = true
  editingRule.value = null
  activeEditorTab.value = 'match_config'
  jsonError.value = ''
  ruleFormRef.value?.clearValidate()
}

async function openRuleDialog(rule?: MockRule) {
  resetRuleForm()
  if (rule) {
    editingRule.value = rule
    ruleForm.name = rule.name
    ruleForm.priority = rule.priority
    ruleForm.match_type = rule.match_type
    ruleForm.match_config = rule.match_config
    ruleForm.response_status = rule.response_status
    ruleForm.response_headers = rule.response_headers
    ruleForm.response_body = rule.response_body
    ruleForm.delay_ms = rule.delay_ms
    ruleForm.enabled = rule.enabled
  }
  ruleDialogVisible.value = true
  await nextTick()
  createEditors()
}

function createEditor(target: HTMLElement | undefined, value: string) {
  if (!target) return undefined
  return monaco.editor.create(target, {
    value,
    language: 'json',
    automaticLayout: true,
    minimap: { enabled: false },
    tabSize: 2,
    fontSize: 13,
    scrollBeyondLastLine: false,
  })
}

function createEditors() {
  disposeEditors()
  matchConfigEditor.value = createEditor(
    matchConfigEditorRef.value,
    formatJson(ruleForm.match_config),
  )
  responseHeadersEditor.value = createEditor(
    responseHeadersEditorRef.value,
    formatJson(ruleForm.response_headers),
  )
  responseBodyEditor.value = createEditor(
    responseBodyEditorRef.value,
    formatJson(ruleForm.response_body),
  )
}

function disposeEditors() {
  matchConfigEditor.value?.dispose()
  responseHeadersEditor.value?.dispose()
  responseBodyEditor.value?.dispose()
  matchConfigEditor.value = undefined
  responseHeadersEditor.value = undefined
  responseBodyEditor.value = undefined
}

function closeRuleDialog() {
  ruleDialogVisible.value = false
  disposeEditors()
}

function collectJsonPayload() {
  const matchConfigText = matchConfigEditor.value?.getValue() ?? '{}'
  const responseHeadersText = responseHeadersEditor.value?.getValue() ?? '{}'
  const responseBodyText = responseBodyEditor.value?.getValue() ?? '{}'

  try {
    return {
      match_config: parseJsonObject(matchConfigText, '匹配配置'),
      response_headers: parseJsonObject(responseHeadersText, '响应头'),
      response_body: parseJsonValue(responseBodyText, '响应体'),
    }
  } catch (error) {
    jsonError.value = (error as Error).message
    return null
  }
}

async function submitRule() {
  if (!ruleFormRef.value || !selectedProjectId.value || !selectedEndpointId.value) {
    return
  }

  const valid = await ruleFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  const jsonPayload = collectJsonPayload()
  if (!jsonPayload) {
    return
  }

  const payload: MockRulePayload = {
    ...ruleForm,
    ...jsonPayload,
  }

  ruleSaving.value = true
  try {
    if (editingRule.value) {
      await updateMockRuleApi(
        selectedProjectId.value,
        selectedEndpointId.value,
        editingRule.value.id,
        payload,
      )
      ElMessage.success('规则已更新')
    } else {
      await createMockRuleApi(selectedProjectId.value, selectedEndpointId.value, payload)
      ElMessage.success('规则已创建')
    }
    closeRuleDialog()
    await fetchRules()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存规则失败'))
  } finally {
    ruleSaving.value = false
  }
}

async function deleteRule(rule: MockRule) {
  if (!selectedProjectId.value || !selectedEndpointId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除规则「${rule.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteMockRuleApi(selectedProjectId.value, selectedEndpointId.value, rule.id)
  ElMessage.success('规则已删除')
  await fetchRules()
}

watch(activeEditorTab, () => {
  nextTick(() => {
    matchConfigEditor.value?.layout()
    responseHeadersEditor.value?.layout()
    responseBodyEditor.value?.layout()
  })
})

onMounted(refreshAll)
onBeforeUnmount(disposeEditors)
</script>
