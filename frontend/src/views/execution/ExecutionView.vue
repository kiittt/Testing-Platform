<template>
  <div class="execution-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>执行控制</strong>
            <span>{{ currentRun ? currentRun.run_no : '选择套件和环境后运行' }}</span>
          </div>
          <el-button
            type="primary"
            :icon="VideoPlay"
            :disabled="!canRun"
            :loading="runCreating"
            @click="createRun"
          >
            运行套件
          </el-button>
          <el-button
            type="warning"
            :icon="CircleClose"
            :disabled="!canCancelCurrentRun"
            :loading="runCanceling"
            @click="cancelCurrentRun"
          >
            取消执行
          </el-button>
          <el-button
            :icon="RefreshRight"
            :disabled="!canRetryCurrentRun"
            :loading="runRetrying"
            @click="retryCurrentRun"
          >
            重试执行
          </el-button>
        </div>
      </template>

      <el-form class="execution-toolbar" label-position="top" @submit.prevent>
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
        <el-form-item label="测试套件">
          <el-select
            v-model="selectedSuiteId"
            class="full-width"
            filterable
            placeholder="请选择套件"
            :disabled="!selectedProjectId"
            :loading="suiteLoading"
            @change="handleSuiteOrEnvironmentChange"
          >
            <el-option
              v-for="suite in suites"
              :key="suite.id"
              :label="`${suite.name}（${getSuiteTypeLabel(suite.suite_type)}）`"
              :value="suite.id"
              :disabled="suite.status !== 'active'"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="运行环境">
          <el-select
            v-model="selectedEnvironmentId"
            class="full-width"
            filterable
            placeholder="请选择环境"
            :disabled="!selectedProjectId"
            :loading="environmentLoading"
            @change="handleSuiteOrEnvironmentChange"
          >
            <el-option
              v-for="environment in environments"
              :key="environment.id"
              :label="`${environment.name}（${environment.code}）`"
              :value="environment.id"
              :disabled="environment.status === 'disabled'"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="任务搜索">
          <el-input
            v-model="runQuery.keyword"
            clearable
            placeholder="执行编号或套件名称"
            :prefix-icon="Search"
            @keyup.enter="searchRuns"
            @clear="searchRuns"
          />
        </el-form-item>
        <el-form-item label="任务状态">
          <el-select
            v-model="runQuery.status"
            class="full-width"
            clearable
            placeholder="全部状态"
            @change="searchRuns"
          >
            <el-option v-for="option in runStatusOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item class="execution-toolbar-actions">
          <el-button type="primary" :icon="Search" @click="searchRuns">查询</el-button>
          <el-button :icon="Refresh" @click="refreshAll">刷新</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <section class="execution-summary-grid">
      <el-card shadow="never">
        <div class="metric">
          <span>总用例</span>
          <strong>{{ currentRun?.total_count ?? 0 }}</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric passed">
          <span>通过</span>
          <strong>{{ currentRun?.passed_count ?? 0 }}</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric failed">
          <span>失败</span>
          <strong>{{ currentRun?.failed_count ?? 0 }}</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric skipped">
          <span>跳过</span>
          <strong>{{ currentRun?.skipped_count ?? 0 }}</strong>
        </div>
      </el-card>
    </section>

    <section class="execution-main-grid">
      <el-card shadow="never">
        <template #header>
          <div class="resource-head">
            <div class="panel-title">
              <strong>执行任务</strong>
              <span>{{ currentRun ? getRunStatusLabel(currentRun.status) : '最近执行记录' }}</span>
            </div>
          </div>
        </template>

        <el-table
          v-loading="runLoading"
          :data="runs"
          stripe
          highlight-current-row
          row-key="id"
          :current-row-key="selectedRunId"
          @current-change="handleRunSelect"
        >
          <el-table-column prop="run_no" label="执行编号" min-width="180" show-overflow-tooltip />
          <el-table-column prop="status" label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="getRunStatusType(row.status)">
                {{ getRunStatusLabel(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="total_count" label="总数" width="80" />
          <el-table-column prop="passed_count" label="通过" width="80" />
          <el-table-column prop="failed_count" label="失败" width="80" />
          <el-table-column prop="duration_ms" label="耗时" width="110">
            <template #default="{ row }">
              {{ formatDuration(row.duration_ms) }}
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" min-width="170">
            <template #default="{ row }">
              {{ formatDateTime(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="130" fixed="right">
            <template #default="{ row }">
              <el-button
                link
                type="warning"
                :disabled="!isRunActive(row.status)"
                @click.stop="cancelRun(row)"
              >
                取消
              </el-button>
              <el-button
                link
                type="primary"
                :disabled="!isRunRetryable(row.status)"
                @click.stop="retryRun(row)"
              >
                重试
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-bar">
          <el-pagination
            v-model:current-page="runQuery.page"
            v-model:page-size="runQuery.page_size"
            background
            layout="total, sizes, prev, pager, next"
            :page-sizes="[10, 20, 50]"
            :total="runTotal"
            @current-change="fetchRuns"
            @size-change="handleRunPageSizeChange"
          />
        </div>
      </el-card>

      <el-card shadow="never">
        <template #header>
          <div class="resource-head">
            <div class="panel-title">
              <strong>用例结果</strong>
              <span>{{ currentRun ? currentRun.run_no : '选择任务后查看' }}</span>
            </div>
          </div>
        </template>

        <el-empty v-if="!currentRun" description="请选择一个执行任务" />
        <el-table v-else v-loading="caseLoading" :data="runCases" stripe>
          <el-table-column prop="case_name" label="用例" min-width="190" show-overflow-tooltip />
          <el-table-column prop="status" label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="getRunCaseStatusType(row.status)">
                {{ getRunCaseStatusLabel(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="duration_ms" label="耗时" width="110">
            <template #default="{ row }">
              {{ formatDuration(row.duration_ms) }}
            </template>
          </el-table-column>
          <el-table-column
            prop="error_message"
            label="失败原因"
            min-width="190"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              {{ row.error_message || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="90">
            <template #default="{ row }">
              <el-button link type="primary" @click="openStepDrawer(row)">步骤</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </section>

    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>执行日志</strong>
            <span>{{ polling ? '轮询中' : '选择执行任务后加载日志' }}</span>
          </div>
          <el-button :icon="Refresh" :disabled="!currentRun" @click="refreshCurrentRun">
            刷新日志
          </el-button>
        </div>
      </template>

      <el-empty v-if="!currentRun" description="请选择一个执行任务" />
      <div v-else ref="logPanelRef" class="log-panel" aria-live="polite">
        <div v-if="runLogs.length === 0" class="log-empty">暂无日志</div>
        <div
          v-for="log in runLogs"
          v-else
          :key="log.id"
          class="log-line"
          :class="`log-line-${log.level}`"
        >
          <span class="log-time">{{ formatDateTime(log.created_at) }}</span>
          <el-tag size="small" :type="getRunLogLevelType(log.level)">
            {{ getRunLogLevelLabel(log.level) }}
          </el-tag>
          <span class="log-message">{{ log.message }}</span>
          <code v-if="hasLogContext(log)" class="log-context">
            {{ stringifyInlineJson(log.context) }}
          </code>
        </div>
      </div>
    </el-card>

    <el-drawer v-model="stepDrawerVisible" title="步骤详情" size="720px">
      <el-table
        v-loading="stepLoading"
        :data="runSteps"
        stripe
        highlight-current-row
        row-key="id"
        :current-row-key="selectedStep?.id"
        @current-change="handleStepSelect"
      >
        <el-table-column prop="step_name" label="步骤" min-width="180" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getRunStepStatusType(row.status)">
              {{ getRunStepStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="duration_ms" label="耗时" width="100">
          <template #default="{ row }">
            {{ formatDuration(row.duration_ms) }}
          </template>
        </el-table-column>
      </el-table>

      <el-tabs v-model="stepDetailTab" class="step-detail-tabs">
        <el-tab-pane label="请求快照" name="request">
          <pre class="snapshot-panel">{{ selectedStepRequest }}</pre>
        </el-tab-pane>
        <el-tab-pane label="响应快照" name="response">
          <pre class="snapshot-panel">{{ selectedStepResponse }}</pre>
        </el-tab-pane>
        <el-tab-pane label="错误信息" name="error">
          <pre class="snapshot-panel">{{ selectedStepError }}</pre>
        </el-tab-pane>
      </el-tabs>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { CircleClose, Refresh, RefreshRight, Search, VideoPlay } from '@element-plus/icons-vue'
import type { TagProps } from 'element-plus'
import { ElMessage } from 'element-plus'
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'

import {
  cancelTestRunApi,
  createTestRunApi,
  getTestRunApi,
  listEnvironmentsApi,
  listProjectsApi,
  listTestRunCasesApi,
  listTestRunLogsApi,
  listTestRunsApi,
  listTestRunStepsApi,
  listTestSuitesApi,
  retryTestRunApi,
} from '@/api/projects'
import { useEnvironmentStore } from '@/stores/environment'
import type {
  Environment,
  Project,
  RunCaseStatus,
  RunLogLevel,
  RunStatus,
  RunStepStatus,
  TestRun,
  TestRunCase,
  TestRunDetail,
  TestRunLog,
  TestRunStep,
  TestSuite,
} from '@/types/project'

type TagType = TagProps['type']
type StepDetailTab = 'request' | 'response' | 'error'

const environmentStore = useEnvironmentStore()
const route = useRoute()

const runStatusOptions: Array<{ label: string; value: RunStatus }> = [
  { label: '等待', value: 'pending' },
  { label: '运行中', value: 'running' },
  { label: '通过', value: 'passed' },
  { label: '失败', value: 'failed' },
  { label: '已取消', value: 'canceled' },
]

const runStatusMeta: Record<RunStatus, { label: string; type: TagType }> = {
  pending: { label: '等待', type: 'info' },
  running: { label: '运行中', type: 'warning' },
  passed: { label: '通过', type: 'success' },
  failed: { label: '失败', type: 'danger' },
  canceled: { label: '已取消', type: 'info' },
}

const runCaseStatusMeta: Record<RunCaseStatus, { label: string; type: TagType }> = {
  pending: { label: '等待', type: 'info' },
  running: { label: '运行中', type: 'warning' },
  passed: { label: '通过', type: 'success' },
  failed: { label: '失败', type: 'danger' },
  skipped: { label: '跳过', type: 'info' },
}

const runStepStatusMeta: Record<RunStepStatus, { label: string; type: TagType }> = {
  passed: { label: '通过', type: 'success' },
  failed: { label: '失败', type: 'danger' },
  skipped: { label: '跳过', type: 'info' },
}

const runLogLevelMeta: Record<RunLogLevel, { label: string; type: TagType }> = {
  info: { label: 'INFO', type: 'info' },
  warning: { label: 'WARN', type: 'warning' },
  error: { label: 'ERROR', type: 'danger' },
}

const suiteTypeLabels = {
  smoke: '冒烟',
  regression: '回归',
  custom: '自定义',
}

const projects = ref<Project[]>([])
const suites = ref<TestSuite[]>([])
const environments = ref<Environment[]>([])
const runs = ref<TestRun[]>([])
const runCases = ref<TestRunCase[]>([])
const runLogs = ref<TestRunLog[]>([])
const runSteps = ref<TestRunStep[]>([])
const selectedProjectId = ref(environmentStore.currentProjectId)
const selectedSuiteId = ref('')
const selectedEnvironmentId = ref(environmentStore.currentEnvironmentId)
const selectedRunId = ref('')
const selectedRunCase = ref<TestRunCase | null>(null)
const selectedStep = ref<TestRunStep | null>(null)
const currentRun = ref<TestRunDetail | null>(null)
const projectLoading = ref(false)
const suiteLoading = ref(false)
const environmentLoading = ref(false)
const runLoading = ref(false)
const caseLoading = ref(false)
const stepLoading = ref(false)
const runCreating = ref(false)
const runCanceling = ref(false)
const runRetrying = ref(false)
const stepDrawerVisible = ref(false)
const stepDetailTab = ref<StepDetailTab>('request')
const runTotal = ref(0)
const polling = ref(false)
const logPanelRef = ref<HTMLElement | null>(null)
let pollTimer: number | undefined

const runQuery = reactive({
  keyword: '',
  status: '' as RunStatus | '',
  page: 1,
  page_size: 10,
})

function getRouteQueryValue(value: unknown) {
  return typeof value === 'string' ? value : ''
}

const canRun = computed(() =>
  Boolean(selectedProjectId.value && selectedSuiteId.value && selectedEnvironmentId.value),
)

const canCancelCurrentRun = computed(() =>
  Boolean(currentRun.value && isRunActive(currentRun.value.status)),
)

const canRetryCurrentRun = computed(() =>
  Boolean(currentRun.value && isRunRetryable(currentRun.value.status)),
)

const selectedStepRequest = computed(() =>
  selectedStep.value ? stringifyJson(selectedStep.value.request_snapshot) : '请选择步骤',
)

const selectedStepResponse = computed(() =>
  selectedStep.value ? stringifyJson(selectedStep.value.response_snapshot) : '请选择步骤',
)

const selectedStepError = computed(() => selectedStep.value?.error_message || '-')

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'medium',
  }).format(new Date(value))
}

function formatDuration(value: number) {
  if (!value) return '-'
  if (value < 1000) return `${value} ms`
  return `${(value / 1000).toFixed(1)} s`
}

function stringifyJson(value: unknown) {
  return JSON.stringify(value, null, 2)
}

function stringifyInlineJson(value: unknown) {
  return JSON.stringify(value)
}

function hasLogContext(log: TestRunLog) {
  return Object.keys(log.context).length > 0
}

function getSuiteTypeLabel(type: TestSuite['suite_type']) {
  return suiteTypeLabels[type]
}

function getRunStatusLabel(status: RunStatus) {
  return runStatusMeta[status].label
}

function getRunStatusType(status: RunStatus) {
  return runStatusMeta[status].type
}

function getRunCaseStatusLabel(status: RunCaseStatus) {
  return runCaseStatusMeta[status].label
}

function getRunCaseStatusType(status: RunCaseStatus) {
  return runCaseStatusMeta[status].type
}

function getRunStepStatusLabel(status: RunStepStatus) {
  return runStepStatusMeta[status].label
}

function getRunStepStatusType(status: RunStepStatus) {
  return runStepStatusMeta[status].type
}

function getRunLogLevelLabel(level: RunLogLevel) {
  return runLogLevelMeta[level].label
}

function getRunLogLevelType(level: RunLogLevel) {
  return runLogLevelMeta[level].type
}

function scrollLogsToBottom() {
  nextTick(() => {
    if (logPanelRef.value) {
      logPanelRef.value.scrollTop = logPanelRef.value.scrollHeight
    }
  })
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

function isRunActive(status: RunStatus) {
  return status === 'pending' || status === 'running'
}

function isRunRetryable(status: RunStatus) {
  return status === 'passed' || status === 'failed' || status === 'canceled'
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
    selectedSuiteId.value = ''
    return
  }

  suiteLoading.value = true
  try {
    const response = await listTestSuitesApi(selectedProjectId.value, {
      status: 'active',
      page: 1,
      page_size: 100,
    })
    suites.value = response.data.data.items
    if (!suites.value.some((suite) => suite.id === selectedSuiteId.value)) {
      selectedSuiteId.value = suites.value[0]?.id ?? ''
    }
  } finally {
    suiteLoading.value = false
  }
}

async function fetchEnvironments() {
  if (!selectedProjectId.value) {
    environments.value = []
    selectedEnvironmentId.value = ''
    environmentStore.clearEnvironmentSelection()
    return
  }

  environmentLoading.value = true
  try {
    const response = await listEnvironmentsApi(selectedProjectId.value)
    environments.value = response.data.data
    if (!environments.value.some((environment) => environment.id === selectedEnvironmentId.value)) {
      selectedEnvironmentId.value = environments.value[0]?.id ?? ''
    }
    const currentEnvironment = environments.value.find(
      (environment) => environment.id === selectedEnvironmentId.value,
    )
    if (currentEnvironment) {
      environmentStore.setEnvironment(currentEnvironment.code, currentEnvironment.id)
    }
  } finally {
    environmentLoading.value = false
  }
}

async function fetchRuns() {
  if (!selectedProjectId.value) {
    runs.value = []
    currentRun.value = null
    selectedRunId.value = ''
    runTotal.value = 0
    return
  }

  runLoading.value = true
  try {
    const response = await listTestRunsApi(selectedProjectId.value, {
      keyword: runQuery.keyword || undefined,
      suite_id: selectedSuiteId.value || undefined,
      environment_id: selectedEnvironmentId.value || undefined,
      status: runQuery.status,
      page: runQuery.page,
      page_size: runQuery.page_size,
    })
    runs.value = response.data.data.items
    runTotal.value = response.data.data.total
    const selectedExists = runs.value.some((run) => run.id === selectedRunId.value)
    if (!selectedExists) {
      selectedRunId.value = runs.value[0]?.id ?? ''
    }
    if (selectedRunId.value) {
      await selectRunById(selectedRunId.value)
    } else {
      currentRun.value = null
      runCases.value = []
      runLogs.value = []
      stopPolling()
    }
  } finally {
    runLoading.value = false
  }
}

async function selectRunById(runId: string) {
  if (!selectedProjectId.value) return

  selectedRunId.value = runId
  const response = await getTestRunApi(selectedProjectId.value, runId)
  currentRun.value = response.data.data
  await fetchCases()
  await fetchLogs()
  if (isRunActive(response.data.data.status)) {
    startPolling()
  } else {
    stopPolling()
  }
}

async function fetchCases() {
  if (!selectedProjectId.value || !selectedRunId.value) {
    runCases.value = []
    return
  }

  caseLoading.value = true
  try {
    const response = await listTestRunCasesApi(selectedProjectId.value, selectedRunId.value)
    runCases.value = response.data.data
  } finally {
    caseLoading.value = false
  }
}

async function fetchLogs(incremental = false) {
  if (!selectedProjectId.value || !selectedRunId.value) {
    runLogs.value = []
    return
  }

  const lastLog = runLogs.value.at(-1)
  const response = await listTestRunLogsApi(
    selectedProjectId.value,
    selectedRunId.value,
    incremental ? lastLog?.id : undefined,
    incremental ? lastLog?.created_at : undefined,
  )
  if (incremental) {
    const existing = new Set(runLogs.value.map((log) => log.id))
    const newLogs = response.data.data.filter((log) => !existing.has(log.id))
    runLogs.value.push(...newLogs)
    if (newLogs.length > 0) {
      scrollLogsToBottom()
    }
  } else {
    runLogs.value = response.data.data
    scrollLogsToBottom()
  }
}

async function createRun() {
  if (!selectedProjectId.value || !selectedSuiteId.value || !selectedEnvironmentId.value) {
    return
  }

  runCreating.value = true
  try {
    const response = await createTestRunApi(selectedProjectId.value, {
      suite_id: selectedSuiteId.value,
      environment_id: selectedEnvironmentId.value,
      trigger_type: 'manual',
    })
    currentRun.value = response.data.data
    selectedRunId.value = response.data.data.id
    runCases.value = response.data.data.cases
    runLogs.value = []
    ElMessage.success('执行任务已创建')
    await fetchRuns()
    startPolling()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '创建执行任务失败'))
  } finally {
    runCreating.value = false
  }
}

async function cancelRun(run: TestRun) {
  if (!selectedProjectId.value || !isRunActive(run.status)) {
    return
  }

  runCanceling.value = true
  try {
    const response = await cancelTestRunApi(selectedProjectId.value, run.id)
    currentRun.value = response.data.data
    selectedRunId.value = response.data.data.id
    runCases.value = response.data.data.cases
    ElMessage.success('执行任务已取消')
    await fetchLogs()
    await fetchRuns()
    stopPolling()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '取消执行任务失败'))
  } finally {
    runCanceling.value = false
  }
}

async function cancelCurrentRun() {
  if (!currentRun.value) {
    return
  }
  await cancelRun(currentRun.value)
}

async function retryRun(run: TestRun) {
  if (!selectedProjectId.value || !isRunRetryable(run.status)) {
    return
  }

  runRetrying.value = true
  try {
    const response = await retryTestRunApi(selectedProjectId.value, run.id)
    currentRun.value = response.data.data
    selectedRunId.value = response.data.data.id
    runCases.value = response.data.data.cases
    runLogs.value = []
    ElMessage.success('重试任务已创建')
    runQuery.keyword = response.data.data.run_no
    runQuery.status = ''
    runQuery.page = 1
    await fetchRuns()
    startPolling()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '重试执行任务失败'))
  } finally {
    runRetrying.value = false
  }
}

async function retryCurrentRun() {
  if (!currentRun.value) {
    return
  }
  await retryRun(currentRun.value)
}

async function refreshCurrentRun() {
  if (!selectedRunId.value) {
    return
  }
  await selectRunById(selectedRunId.value)
}

async function pollCurrentRun() {
  if (!selectedProjectId.value || !selectedRunId.value) {
    stopPolling()
    return
  }
  try {
    const response = await getTestRunApi(selectedProjectId.value, selectedRunId.value)
    currentRun.value = response.data.data
    runCases.value = response.data.data.cases
    await fetchLogs(true)
    if (!isRunActive(response.data.data.status)) {
      await fetchRuns()
      stopPolling()
    }
  } catch {
    stopPolling()
  }
}

function startPolling() {
  if (pollTimer !== undefined) return
  polling.value = true
  pollTimer = window.setInterval(() => {
    pollCurrentRun()
  }, 2500)
}

function stopPolling() {
  if (pollTimer !== undefined) {
    window.clearInterval(pollTimer)
    pollTimer = undefined
  }
  polling.value = false
}

async function openStepDrawer(runCase: TestRunCase) {
  if (!selectedProjectId.value || !selectedRunId.value) {
    return
  }
  selectedRunCase.value = runCase
  selectedStep.value = null
  stepDetailTab.value = 'request'
  stepDrawerVisible.value = true
  stepLoading.value = true
  try {
    const response = await listTestRunStepsApi(
      selectedProjectId.value,
      selectedRunId.value,
      runCase.id,
    )
    runSteps.value = response.data.data
    selectedStep.value = runSteps.value[0] ?? null
  } finally {
    stepLoading.value = false
  }
}

function handleRunSelect(run: TestRun | null) {
  if (run) {
    selectRunById(run.id)
  }
}

function handleStepSelect(step: TestRunStep | null) {
  if (step) {
    selectedStep.value = step
  }
}

async function handleProjectChange(projectId: string) {
  selectedProjectId.value = projectId
  environmentStore.setCurrentProject(projectId)
  selectedSuiteId.value = ''
  selectedEnvironmentId.value = ''
  selectedRunId.value = ''
  currentRun.value = null
  runLogs.value = []
  stopPolling()
  await fetchSuites()
  await fetchEnvironments()
  await fetchRuns()
}

async function handleSuiteOrEnvironmentChange() {
  runQuery.page = 1
  selectedRunId.value = ''
  currentRun.value = null
  runLogs.value = []
  stopPolling()
  await fetchRuns()
}

function searchRuns() {
  runQuery.page = 1
  fetchRuns()
}

function handleRunPageSizeChange() {
  runQuery.page = 1
  fetchRuns()
}

async function refreshAll() {
  await fetchProjects()
  await fetchSuites()
  await fetchEnvironments()
  await fetchRuns()
}

onMounted(async () => {
  const routeProjectId = getRouteQueryValue(route.query.project_id)
  const routeSuiteId = getRouteQueryValue(route.query.suite_id)
  const routeEnvironmentId = getRouteQueryValue(route.query.environment_id)
  const routeRunId = getRouteQueryValue(route.query.run_id)
  const routeKeyword = getRouteQueryValue(route.query.keyword)

  if (routeProjectId) {
    selectedProjectId.value = routeProjectId
    environmentStore.setCurrentProject(routeProjectId)
  }
  if (routeSuiteId) {
    selectedSuiteId.value = routeSuiteId
  }
  if (routeEnvironmentId) {
    selectedEnvironmentId.value = routeEnvironmentId
  }
  if (routeRunId) {
    selectedRunId.value = routeRunId
  }
  if (routeKeyword) {
    runQuery.keyword = routeKeyword
  }

  await refreshAll()
})

onBeforeUnmount(() => {
  stopPolling()
})
</script>
