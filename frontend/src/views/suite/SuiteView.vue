<template>
  <div class="suite-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>套件列表</strong>
            <span>按项目维护冒烟、回归与自定义套件</span>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            :disabled="!selectedProjectId"
            @click="openSuiteDialog()"
          >
            新增套件
          </el-button>
        </div>
      </template>

      <el-form class="suite-toolbar" label-position="top" @submit.prevent>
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
        <el-form-item label="搜索">
          <el-input
            v-model="query.keyword"
            clearable
            placeholder="套件名称或 Cron"
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item label="类型">
          <el-select
            v-model="query.suite_type"
            class="full-width"
            clearable
            placeholder="全部类型"
            @change="handleSearch"
          >
            <el-option v-for="option in suiteTypeOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select
            v-model="query.priority"
            class="full-width"
            clearable
            placeholder="全部优先级"
            @change="handleSearch"
          >
            <el-option v-for="option in priorityOptions" :key="option.value" v-bind="option" />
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
            <el-option v-for="option in suiteStatusOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item class="suite-toolbar-actions">
          <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
          <el-button :icon="Refresh" @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        v-loading="suiteLoading"
        :data="suites"
        stripe
        highlight-current-row
        row-key="id"
        :current-row-key="selectedSuiteId"
        @current-change="handleSuiteSelect"
      >
        <el-table-column prop="name" label="套件名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="suite_type" label="类型" width="110">
          <template #default="{ row }">
            <el-tag :type="getSuiteTypeMeta(row.suite_type).type">
              {{ getSuiteTypeMeta(row.suite_type).label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)">{{ row.priority }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="schedule_enabled" label="定时" width="90">
          <template #default="{ row }">
            <el-tag :type="row.schedule_enabled ? 'success' : 'info'">
              {{ row.schedule_enabled ? '开启' : '关闭' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getSuiteStatusMeta(row.status).type">
              {{ getSuiteStatusMeta(row.status).label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" min-width="170">
          <template #default="{ row }">
            {{ formatDateTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="selectSuite(row)">详情</el-button>
            <el-button link type="primary" @click.stop="openSuiteDialog(row)">编辑</el-button>
            <el-dropdown
              trigger="click"
              @command="(status: string | number | object) => changeSuiteStatus(row, status)"
            >
              <el-button link type="primary" @click.stop>状态</el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    v-for="option in suiteStatusOptions"
                    :key="option.value"
                    :command="option.value"
                    :disabled="row.status === option.value"
                  >
                    {{ option.label }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button link type="danger" @click.stop="deleteSuite(row)">删除</el-button>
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
          @current-change="fetchSuites"
          @size-change="handlePageSizeChange"
        />
      </div>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>套件详情</strong>
            <span>{{ selectedSuite ? selectedSuite.name : '选择套件后维护用例顺序' }}</span>
          </div>
          <el-button type="primary" :icon="Plus" :disabled="!selectedSuite" @click="openCasePicker">
            添加用例
          </el-button>
        </div>
      </template>

      <el-empty v-if="!selectedSuite" description="请选择一个测试套件" />
      <div v-else class="suite-detail">
        <el-descriptions :column="2" border class="detail-summary">
          <el-descriptions-item label="套件类型">
            {{ getSuiteTypeMeta(selectedSuite.suite_type).label }}
          </el-descriptions-item>
          <el-descriptions-item label="优先级">
            {{ selectedSuite.priority }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            {{ getSuiteStatusMeta(selectedSuite.status).label }}
          </el-descriptions-item>
          <el-descriptions-item label="定时">
            {{ selectedSuite.schedule_enabled ? selectedSuite.cron_expr || '已开启' : '未开启' }}
          </el-descriptions-item>
        </el-descriptions>

        <el-table v-loading="suiteCaseLoading" :data="suiteCases" stripe>
          <el-table-column prop="run_order" label="顺序" width="120">
            <template #default="{ row }">
              <el-input-number
                v-model="row.run_order"
                :min="1"
                controls-position="right"
                size="small"
                @change="() => updateSuiteCaseOrder(row)"
              />
            </template>
          </el-table-column>
          <el-table-column label="用例名称" min-width="190" show-overflow-tooltip>
            <template #default="{ row }">
              {{ row.case?.name ?? row.case_id }}
            </template>
          </el-table-column>
          <el-table-column label="类型" width="90">
            <template #default="{ row }">
              <el-tag v-if="row.case" :type="getCaseTypeMeta(row.case.case_type).type">
                {{ getCaseTypeMeta(row.case.case_type).label }}
              </el-tag>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column label="优先级" width="90">
            <template #default="{ row }">
              <el-tag v-if="row.case" :type="getPriorityType(row.case.priority)">
                {{ row.case.priority }}
              </el-tag>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column label="启用" width="90">
            <template #default="{ row }">
              <el-switch
                v-model="row.enabled"
                inline-prompt
                active-text="开"
                inactive-text="关"
                @change="() => updateSuiteCaseEnabled(row)"
              />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="90">
            <template #default="{ row }">
              <el-button link type="danger" @click="removeSuiteCase(row)">移除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <el-dialog
      v-model="suiteDialogVisible"
      :title="editingSuite ? '编辑套件' : '新增套件'"
      width="620px"
    >
      <el-form ref="suiteFormRef" :model="suiteForm" :rules="suiteRules" label-position="top">
        <el-form-item label="套件名称" prop="name">
          <el-input v-model="suiteForm.name" maxlength="255" placeholder="例如：核心冒烟测试" />
        </el-form-item>
        <div class="suite-form-grid">
          <el-form-item label="套件类型" prop="suite_type">
            <el-select v-model="suiteForm.suite_type" class="full-width">
              <el-option v-for="option in suiteTypeOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
          <el-form-item label="优先级" prop="priority">
            <el-select v-model="suiteForm.priority" class="full-width">
              <el-option v-for="option in priorityOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态" prop="status">
            <el-select v-model="suiteForm.status" class="full-width">
              <el-option v-for="option in suiteStatusOptions" :key="option.value" v-bind="option" />
            </el-select>
          </el-form-item>
        </div>
        <div class="suite-schedule-row">
          <el-form-item label="定时执行" prop="schedule_enabled">
            <el-switch
              v-model="suiteForm.schedule_enabled"
              active-text="开启"
              inactive-text="关闭"
              inline-prompt
            />
          </el-form-item>
          <el-form-item label="Cron 表达式" prop="cron_expr">
            <el-input
              v-model="suiteForm.cron_expr"
              maxlength="64"
              placeholder="例如：0 9 * * *"
              :disabled="!suiteForm.schedule_enabled"
            />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="suiteDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="suiteSaving" @click="submitSuite">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="casePickerVisible" title="添加用例" width="760px">
      <el-form class="case-picker-toolbar" label-position="top" @submit.prevent>
        <el-form-item label="搜索">
          <el-input
            v-model="caseQuery.keyword"
            clearable
            placeholder="用例名称或描述"
            :prefix-icon="Search"
            @keyup.enter="searchCandidateCases"
            @clear="searchCandidateCases"
          />
        </el-form-item>
        <el-form-item label="类型">
          <el-select
            v-model="caseQuery.case_type"
            class="full-width"
            clearable
            placeholder="全部类型"
            @change="searchCandidateCases"
          >
            <el-option v-for="option in caseTypeOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select
            v-model="caseQuery.status"
            class="full-width"
            clearable
            placeholder="全部状态"
            @change="searchCandidateCases"
          >
            <el-option v-for="option in caseStatusOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item class="suite-toolbar-actions">
          <el-button type="primary" :icon="Search" @click="searchCandidateCases">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table v-loading="caseLoading" :data="candidateCases" stripe>
        <el-table-column prop="name" label="用例名称" min-width="210" show-overflow-tooltip />
        <el-table-column prop="case_type" label="类型" width="90">
          <template #default="{ row }">
            <el-tag :type="getCaseTypeMeta(row.case_type).type">
              {{ getCaseTypeMeta(row.case_type).label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="90">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)">{{ row.priority }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="getCaseStatusMeta(row.status).type">
              {{ getCaseStatusMeta(row.status).label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90">
          <template #default="{ row }">
            <el-button
              link
              type="primary"
              :disabled="selectedCaseIds.has(row.id)"
              @click="addCaseToSuite(row)"
            >
              {{ selectedCaseIds.has(row.id) ? '已添加' : '添加' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <el-pagination
          v-model:current-page="caseQuery.page"
          v-model:page-size="caseQuery.page_size"
          background
          layout="total, sizes, prev, pager, next"
          :page-sizes="[10, 20, 50]"
          :total="caseTotal"
          @current-change="fetchCandidateCases"
          @size-change="handleCasePageSizeChange"
        />
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'

import {
  createTestSuiteApi,
  createTestSuiteCaseApi,
  deleteTestSuiteApi,
  deleteTestSuiteCaseApi,
  listProjectsApi,
  listTestCasesApi,
  listTestSuiteCasesApi,
  listTestSuitesApi,
  updateTestSuiteApi,
  updateTestSuiteCaseApi,
  updateTestSuiteStatusApi,
} from '@/api/projects'
import { useEnvironmentStore } from '@/stores/environment'
import type {
  CasePriority,
  CaseStatus,
  CaseType,
  Project,
  SuitePriority,
  SuiteStatus,
  SuiteType,
  TestCase,
  TestSuite,
  TestSuiteCase,
  TestSuitePayload,
} from '@/types/project'

type TagType = TagProps['type']

const environmentStore = useEnvironmentStore()

const suiteTypeOptions: Array<{ label: string; value: SuiteType }> = [
  { label: '冒烟', value: 'smoke' },
  { label: '回归', value: 'regression' },
  { label: '自定义', value: 'custom' },
]

const priorityOptions: Array<{ label: string; value: SuitePriority }> = [
  { label: 'P0', value: 'P0' },
  { label: 'P1', value: 'P1' },
  { label: 'P2', value: 'P2' },
]

const suiteStatusOptions: Array<{ label: string; value: SuiteStatus }> = [
  { label: '启用', value: 'active' },
  { label: '停用', value: 'disabled' },
]

const caseTypeOptions: Array<{ label: string; value: CaseType }> = [
  { label: '接口', value: 'api' },
  { label: 'UI', value: 'ui' },
  { label: '混合', value: 'mixed' },
]

const caseStatusOptions: Array<{ label: string; value: CaseStatus }> = [
  { label: '草稿', value: 'draft' },
  { label: '启用', value: 'active' },
  { label: '停用', value: 'disabled' },
]

const suiteTypeMeta: Record<SuiteType, { label: string; type: TagType }> = {
  smoke: { label: '冒烟', type: 'success' },
  regression: { label: '回归', type: 'warning' },
  custom: { label: '自定义', type: 'primary' },
}

const suiteStatusMeta: Record<SuiteStatus, { label: string; type: TagType }> = {
  active: { label: '启用', type: 'success' },
  disabled: { label: '停用', type: 'danger' },
}

const caseTypeMeta: Record<CaseType, { label: string; type: TagType }> = {
  api: { label: '接口', type: 'success' },
  ui: { label: 'UI', type: 'warning' },
  mixed: { label: '混合', type: 'primary' },
}

const caseStatusMeta: Record<CaseStatus, { label: string; type: TagType }> = {
  draft: { label: '草稿', type: 'info' },
  active: { label: '启用', type: 'success' },
  disabled: { label: '停用', type: 'danger' },
}

const projects = ref<Project[]>([])
const suites = ref<TestSuite[]>([])
const suiteCases = ref<TestSuiteCase[]>([])
const candidateCases = ref<TestCase[]>([])
const total = ref(0)
const caseTotal = ref(0)
const selectedProjectId = ref(environmentStore.currentProjectId)
const selectedSuiteId = ref('')
const projectLoading = ref(false)
const suiteLoading = ref(false)
const suiteCaseLoading = ref(false)
const caseLoading = ref(false)
const suiteSaving = ref(false)
const suiteDialogVisible = ref(false)
const casePickerVisible = ref(false)
const editingSuite = ref<TestSuite | null>(null)
const suiteFormRef = ref<FormInstance>()

const selectedSuite = computed(
  () => suites.value.find((item) => item.id === selectedSuiteId.value) ?? null,
)

const selectedCaseIds = computed(() => new Set(suiteCases.value.map((item) => item.case_id)))

const query = reactive({
  keyword: '',
  suite_type: '' as SuiteType | '',
  priority: '' as SuitePriority | '',
  status: '' as SuiteStatus | '',
  page: 1,
  page_size: 10,
})

const caseQuery = reactive({
  keyword: '',
  case_type: '' as CaseType | '',
  status: 'active' as CaseStatus | '',
  page: 1,
  page_size: 10,
})

const suiteForm = reactive<TestSuitePayload>({
  name: '',
  suite_type: 'custom',
  priority: 'P1',
  owner_id: null,
  schedule_enabled: false,
  cron_expr: '',
  status: 'active',
})

const suiteRules: FormRules<TestSuitePayload> = {
  name: [{ required: true, message: '请输入套件名称', trigger: 'blur' }],
  suite_type: [{ required: true, message: '请选择套件类型', trigger: 'change' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function getSuiteTypeMeta(type: SuiteType) {
  return suiteTypeMeta[type]
}

function getSuiteStatusMeta(status: SuiteStatus) {
  return suiteStatusMeta[status]
}

function getCaseTypeMeta(type: CaseType) {
  return caseTypeMeta[type]
}

function getCaseStatusMeta(status: CaseStatus) {
  return caseStatusMeta[status]
}

function getPriorityType(priority: SuitePriority | CasePriority): TagType {
  if (priority === 'P0') return 'danger'
  if (priority === 'P1') return 'warning'
  return 'info'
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

async function fetchSuites() {
  if (!selectedProjectId.value) {
    suites.value = []
    suiteCases.value = []
    selectedSuiteId.value = ''
    total.value = 0
    return
  }

  suiteLoading.value = true
  try {
    const response = await listTestSuitesApi(selectedProjectId.value, {
      keyword: query.keyword || undefined,
      suite_type: query.suite_type,
      priority: query.priority,
      status: query.status,
      page: query.page,
      page_size: query.page_size,
    })
    suites.value = response.data.data.items
    total.value = response.data.data.total

    const selectedExists = suites.value.some((item) => item.id === selectedSuiteId.value)
    if (!selectedExists) {
      selectedSuiteId.value = suites.value[0]?.id ?? ''
    }

    if (selectedSuiteId.value) {
      await fetchSuiteCases()
    } else {
      suiteCases.value = []
    }
  } finally {
    suiteLoading.value = false
  }
}

async function fetchSuiteCases() {
  if (!selectedProjectId.value || !selectedSuiteId.value) {
    suiteCases.value = []
    return
  }

  suiteCaseLoading.value = true
  try {
    const response = await listTestSuiteCasesApi(selectedProjectId.value, selectedSuiteId.value)
    suiteCases.value = response.data.data
  } finally {
    suiteCaseLoading.value = false
  }
}

async function fetchCandidateCases() {
  if (!selectedProjectId.value) {
    candidateCases.value = []
    caseTotal.value = 0
    return
  }

  caseLoading.value = true
  try {
    const response = await listTestCasesApi(selectedProjectId.value, {
      keyword: caseQuery.keyword || undefined,
      case_type: caseQuery.case_type,
      status: caseQuery.status,
      page: caseQuery.page,
      page_size: caseQuery.page_size,
    })
    candidateCases.value = response.data.data.items
    caseTotal.value = response.data.data.total
  } finally {
    caseLoading.value = false
  }
}

async function refreshAll() {
  await fetchProjects()
  await fetchSuites()
}

async function handleProjectChange(projectId: string) {
  selectedProjectId.value = projectId
  environmentStore.setCurrentProject(projectId)
  selectedSuiteId.value = ''
  query.page = 1
  casePickerVisible.value = false
  await fetchSuites()
}

function handleSuiteSelect(suite: TestSuite | null) {
  if (suite) {
    selectSuite(suite)
  }
}

async function selectSuite(suite: TestSuite) {
  selectedSuiteId.value = suite.id
  await fetchSuiteCases()
}

function handleSearch() {
  query.page = 1
  fetchSuites()
}

function resetSearch() {
  query.keyword = ''
  query.suite_type = ''
  query.priority = ''
  query.status = ''
  query.page = 1
  fetchSuites()
}

function handlePageSizeChange() {
  query.page = 1
  fetchSuites()
}

function handleCasePageSizeChange() {
  caseQuery.page = 1
  fetchCandidateCases()
}

function searchCandidateCases() {
  caseQuery.page = 1
  fetchCandidateCases()
}

function resetSuiteForm() {
  suiteForm.name = ''
  suiteForm.suite_type = 'custom'
  suiteForm.priority = 'P1'
  suiteForm.owner_id = null
  suiteForm.schedule_enabled = false
  suiteForm.cron_expr = ''
  suiteForm.status = 'active'
  editingSuite.value = null
  suiteFormRef.value?.clearValidate()
}

function openSuiteDialog(suite?: TestSuite) {
  resetSuiteForm()
  if (suite) {
    editingSuite.value = suite
    suiteForm.name = suite.name
    suiteForm.suite_type = suite.suite_type
    suiteForm.priority = suite.priority
    suiteForm.owner_id = suite.owner_id
    suiteForm.schedule_enabled = suite.schedule_enabled
    suiteForm.cron_expr = suite.cron_expr ?? ''
    suiteForm.status = suite.status
  }
  suiteDialogVisible.value = true
}

async function submitSuite() {
  if (!suiteFormRef.value || !selectedProjectId.value) {
    return
  }

  const valid = await suiteFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  const payload: TestSuitePayload = {
    ...suiteForm,
    cron_expr: suiteForm.schedule_enabled ? suiteForm.cron_expr || null : null,
  }

  suiteSaving.value = true
  try {
    if (editingSuite.value) {
      await updateTestSuiteApi(selectedProjectId.value, editingSuite.value.id, payload)
      ElMessage.success('套件已更新')
    } else {
      const response = await createTestSuiteApi(selectedProjectId.value, payload)
      selectedSuiteId.value = response.data.data.id
      ElMessage.success('套件已创建')
    }
    suiteDialogVisible.value = false
    await fetchSuites()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存套件失败'))
  } finally {
    suiteSaving.value = false
  }
}

async function changeSuiteStatus(suite: TestSuite, status: string | number | object) {
  if (!selectedProjectId.value || typeof status !== 'string' || suite.status === status) {
    return
  }

  try {
    await updateTestSuiteStatusApi(selectedProjectId.value, suite.id, status as SuiteStatus)
    ElMessage.success('状态已更新')
    await fetchSuites()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '状态更新失败'))
  }
}

async function deleteSuite(suite: TestSuite) {
  if (!selectedProjectId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除套件「${suite.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteTestSuiteApi(selectedProjectId.value, suite.id)
  ElMessage.success('套件已删除')
  if (selectedSuiteId.value === suite.id) {
    selectedSuiteId.value = ''
  }
  await fetchSuites()
}

async function openCasePicker() {
  caseQuery.keyword = ''
  caseQuery.case_type = ''
  caseQuery.status = 'active'
  caseQuery.page = 1
  casePickerVisible.value = true
  await fetchCandidateCases()
}

async function addCaseToSuite(testCase: TestCase) {
  if (!selectedProjectId.value || !selectedSuiteId.value) {
    return
  }

  const nextOrder =
    suiteCases.value.reduce((maxOrder, item) => Math.max(maxOrder, item.run_order), 0) + 1

  try {
    await createTestSuiteCaseApi(selectedProjectId.value, selectedSuiteId.value, {
      case_id: testCase.id,
      run_order: nextOrder,
      enabled: true,
    })
    ElMessage.success('用例已添加')
    await fetchSuiteCases()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '添加用例失败'))
  }
}

async function updateSuiteCaseOrder(suiteCase: TestSuiteCase) {
  await updateSuiteCase(suiteCase, { run_order: suiteCase.run_order })
}

async function updateSuiteCaseEnabled(suiteCase: TestSuiteCase) {
  await updateSuiteCase(suiteCase, { enabled: suiteCase.enabled })
}

async function updateSuiteCase(
  suiteCase: TestSuiteCase,
  payload: { run_order?: number; enabled?: boolean },
) {
  if (!selectedProjectId.value || !selectedSuiteId.value) {
    return
  }

  try {
    await updateTestSuiteCaseApi(
      selectedProjectId.value,
      selectedSuiteId.value,
      suiteCase.id,
      payload,
    )
    await fetchSuiteCases()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '更新套件用例失败'))
    await fetchSuiteCases()
  }
}

async function removeSuiteCase(suiteCase: TestSuiteCase) {
  if (!selectedProjectId.value || !selectedSuiteId.value) {
    return
  }

  await ElMessageBox.confirm(
    `确认从套件中移除「${suiteCase.case?.name ?? suiteCase.case_id}」？`,
    '移除确认',
    {
      confirmButtonText: '移除',
      cancelButtonText: '取消',
      type: 'warning',
    },
  )
  await deleteTestSuiteCaseApi(selectedProjectId.value, selectedSuiteId.value, suiteCase.id)
  ElMessage.success('用例已移除')
  await fetchSuiteCases()
}

onMounted(refreshAll)
</script>
