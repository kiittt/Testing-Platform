<template>
  <div class="report-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>报告总览</strong>
            <span>{{
              selectedProject ? `${selectedProject.name}（${selectedProject.code}）` : '请选择项目'
            }}</span>
          </div>
          <el-button :icon="Refresh" :loading="reportLoading" @click="refreshReports">
            刷新
          </el-button>
          <el-button :icon="Download" :disabled="runs.length === 0" @click="exportReportsCsv">
            导出 CSV
          </el-button>
        </div>
      </template>

      <el-form class="report-toolbar" label-position="top" @submit.prevent>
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
        <el-form-item label="报告搜索">
          <el-input
            v-model="reportQuery.keyword"
            clearable
            placeholder="执行编号"
            :prefix-icon="Search"
            @keyup.enter="searchReports"
            @clear="searchReports"
          />
        </el-form-item>
        <el-form-item label="执行状态">
          <el-select
            v-model="reportQuery.status"
            class="full-width"
            clearable
            placeholder="全部状态"
            @change="searchReports"
          >
            <el-option v-for="option in runStatusOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item class="report-toolbar-actions">
          <el-button type="primary" :icon="Search" @click="searchReports">查询</el-button>
          <el-button :icon="Refresh" @click="refreshReports">刷新</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <section class="report-summary-grid">
      <el-card shadow="never">
        <div class="metric">
          <span>报告数</span>
          <strong>{{ runs.length }}</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric passed">
          <span>用例通过率</span>
          <strong>{{ reportSummary.passRate }}%</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric failed">
          <span>失败用例</span>
          <strong>{{ reportSummary.failedCases }}</strong>
        </div>
      </el-card>
      <el-card shadow="never">
        <div class="metric skipped">
          <span>平均耗时</span>
          <strong>{{ reportSummary.averageDuration }}</strong>
        </div>
      </el-card>
    </section>

    <section class="report-main-grid">
      <el-card shadow="never">
        <template #header>
          <div class="panel-title">
            <strong>近 7 天趋势</strong>
            <span>按执行创建时间聚合</span>
          </div>
        </template>
        <div class="trend-chart">
          <div v-for="item in trendItems" :key="item.key" class="trend-column">
            <div class="trend-bar-track">
              <div
                class="trend-bar"
                :class="{ 'trend-bar-empty': item.total === 0 }"
                :style="{ height: `${item.height}%` }"
              />
            </div>
            <strong>{{ item.passRate }}%</strong>
            <span>{{ item.label }}</span>
            <small>{{ item.total }} 次</small>
          </div>
        </div>
      </el-card>

      <el-card shadow="never">
        <template #header>
          <div class="panel-title">
            <strong>状态分布</strong>
            <span>最近 {{ runs.length }} 条执行</span>
          </div>
        </template>
        <div class="status-distribution">
          <div v-for="item in statusDistribution" :key="item.status" class="status-row">
            <div class="status-row-head">
              <el-tag :type="getRunStatusType(item.status)">
                {{ getRunStatusLabel(item.status) }}
              </el-tag>
              <span>{{ item.count }} 次</span>
            </div>
            <div class="status-track">
              <div class="status-fill" :style="{ width: `${item.percent}%` }" />
            </div>
          </div>
        </div>
      </el-card>
    </section>

    <section class="report-main-grid">
      <el-card shadow="never">
        <template #header>
          <div class="resource-head">
            <div class="panel-title">
              <strong>最近报告</strong>
              <span>按执行时间倒序</span>
            </div>
          </div>
        </template>

        <el-table v-loading="reportLoading" :data="runs" stripe row-key="id">
          <el-table-column prop="run_no" label="报告编号" min-width="180" show-overflow-tooltip />
          <el-table-column prop="status" label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="getRunStatusType(row.status)">
                {{ getRunStatusLabel(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="套件" min-width="150" show-overflow-tooltip>
            <template #default="{ row }">
              {{ getSuiteName(row.suite_id) }}
            </template>
          </el-table-column>
          <el-table-column label="环境" min-width="130" show-overflow-tooltip>
            <template #default="{ row }">
              {{ getEnvironmentName(row.environment_id) }}
            </template>
          </el-table-column>
          <el-table-column label="通过率" width="100">
            <template #default="{ row }"> {{ getRunPassRate(row) }}% </template>
          </el-table-column>
          <el-table-column label="失败/跳过" width="110">
            <template #default="{ row }">
              {{ row.failed_count }} / {{ row.skipped_count }}
            </template>
          </el-table-column>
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
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" :icon="Document" @click="openReportDetail(row)">
                报告
              </el-button>
              <el-button link type="primary" :icon="VideoPlay" @click="openExecution(row)">
                查看执行
              </el-button>
              <el-button
                link
                type="primary"
                :icon="RefreshRight"
                :disabled="!isRunRetryable(row.status)"
                :loading="retryingRunId === row.id"
                @click="retryRun(row)"
              >
                重试
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card shadow="never">
        <template #header>
          <div class="panel-title">
            <strong>失败与取消</strong>
            <span>待复核执行</span>
          </div>
        </template>

        <el-empty v-if="riskRuns.length === 0" description="暂无待复核报告" />
        <el-table v-else :data="riskRuns" stripe row-key="id">
          <el-table-column prop="run_no" label="报告" min-width="170" show-overflow-tooltip />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getRunStatusType(row.status)">
                {{ getRunStatusLabel(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="影响" width="90">
            <template #default="{ row }">
              {{ row.failed_count || row.skipped_count }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button link type="primary" @click="openExecution(row)">定位</el-button>
              <el-button
                link
                type="primary"
                :loading="retryingRunId === row.id"
                @click="retryRun(row)"
              >
                重试
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </section>

    <el-drawer
      v-model="reportDrawerVisible"
      :title="selectedReport ? `${selectedReport.run_no} 报告详情` : '报告详情'"
      size="760px"
    >
      <div v-if="selectedReport" class="report-detail">
        <section class="report-detail-summary">
          <div>
            <span>状态</span>
            <el-tag :type="getRunStatusType(selectedReport.status)">
              {{ getRunStatusLabel(selectedReport.status) }}
            </el-tag>
          </div>
          <div>
            <span>通过率</span>
            <strong>{{ getRunPassRate(selectedReport) }}%</strong>
          </div>
          <div>
            <span>通过用例</span>
            <strong>{{ selectedReport.passed_count }} / {{ selectedReport.total_count }}</strong>
          </div>
          <div>
            <span>耗时</span>
            <strong>{{ formatDuration(selectedReport.duration_ms) }}</strong>
          </div>
        </section>

        <el-tabs v-model="reportDetailTab">
          <el-tab-pane label="用例结果" name="cases">
            <el-table v-loading="reportDetailLoading" :data="selectedReport.cases" stripe>
              <el-table-column
                prop="case_name"
                label="用例"
                min-width="200"
                show-overflow-tooltip
              />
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
                label="错误信息"
                min-width="180"
                show-overflow-tooltip
              >
                <template #default="{ row }">
                  {{ row.error_message || '-' }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="90">
                <template #default="{ row }">
                  <el-button link type="primary" @click="openReportStepDrawer(row)">步骤</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          <el-tab-pane label="执行日志" name="logs">
            <div v-loading="reportDetailLoading" class="report-log-list">
              <div v-if="selectedReportLogs.length === 0" class="log-empty">暂无日志</div>
              <div
                v-for="log in selectedReportLogs"
                v-else
                :key="log.id"
                class="report-log-line"
                :class="`report-log-line-${log.level}`"
              >
                <span>{{ formatDateTime(log.created_at) }}</span>
                <el-tag size="small" :type="getRunLogLevelType(log.level)">
                  {{ getRunLogLevelLabel(log.level) }}
                </el-tag>
                <strong>{{ log.message }}</strong>
                <code v-if="hasLogContext(log)">{{ stringifyInlineJson(log.context) }}</code>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-drawer>

    <el-drawer
      v-model="reportStepDrawerVisible"
      :title="selectedReportCase ? `${selectedReportCase.case_name} 步骤详情` : '步骤详情'"
      size="720px"
      append-to-body
    >
      <el-empty v-if="!selectedReportCase" description="请选择用例" />
      <div v-else class="report-step-detail">
        <el-table
          v-loading="reportStepLoading"
          :data="selectedReportSteps"
          stripe
          highlight-current-row
          row-key="id"
          :current-row-key="selectedReportStep?.id"
          @current-change="handleReportStepSelect"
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
        <el-empty
          v-if="!reportStepLoading && selectedReportSteps.length === 0"
          description="暂无步骤快照"
        />

        <el-tabs v-model="reportStepDetailTab" class="step-detail-tabs">
          <el-tab-pane label="请求快照" name="request">
            <pre class="snapshot-panel">{{ selectedReportStepRequest }}</pre>
          </el-tab-pane>
          <el-tab-pane label="响应快照" name="response">
            <pre class="snapshot-panel">{{ selectedReportStepResponse }}</pre>
          </el-tab-pane>
          <el-tab-pane label="错误信息" name="error">
            <pre class="snapshot-panel">{{ selectedReportStepError }}</pre>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import {
  Document,
  Download,
  Refresh,
  RefreshRight,
  Search,
  VideoPlay,
} from '@element-plus/icons-vue'
import type { TagProps } from 'element-plus'
import { ElMessage } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import {
  getTestRunApi,
  listEnvironmentsApi,
  listProjectsApi,
  listTestRunLogsApi,
  listTestRunStepsApi,
  listTestRunsApi,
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

const router = useRouter()
const environmentStore = useEnvironmentStore()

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

const runLogLevelMeta: Record<RunLogLevel, { label: string; type: TagType }> = {
  info: { label: 'INFO', type: 'info' },
  warning: { label: 'WARN', type: 'warning' },
  error: { label: 'ERROR', type: 'danger' },
}

const runStepStatusMeta: Record<RunStepStatus, { label: string; type: TagType }> = {
  passed: { label: '通过', type: 'success' },
  failed: { label: '失败', type: 'danger' },
  skipped: { label: '跳过', type: 'info' },
}

const projects = ref<Project[]>([])
const suites = ref<TestSuite[]>([])
const environments = ref<Environment[]>([])
const runs = ref<TestRun[]>([])
const selectedProjectId = ref(environmentStore.currentProjectId)
const projectLoading = ref(false)
const reportLoading = ref(false)
const reportDetailLoading = ref(false)
const retryingRunId = ref('')
const reportDrawerVisible = ref(false)
const reportStepDrawerVisible = ref(false)
const selectedReport = ref<TestRunDetail | null>(null)
const selectedReportLogs = ref<TestRunLog[]>([])
const selectedReportCase = ref<TestRunCase | null>(null)
const selectedReportSteps = ref<TestRunStep[]>([])
const selectedReportStep = ref<TestRunStep | null>(null)
const reportDetailTab = ref<'cases' | 'logs'>('cases')
const reportStepDetailTab = ref<StepDetailTab>('request')
const reportStepLoading = ref(false)

const reportQuery = reactive({
  keyword: '',
  status: '' as RunStatus | '',
})

const selectedProject = computed(
  () => projects.value.find((project) => project.id === selectedProjectId.value) ?? null,
)

const suiteNameMap = computed(
  () => new Map(suites.value.map((suite) => [suite.id, suite.name] as const)),
)

const environmentNameMap = computed(
  () =>
    new Map(
      environments.value.map(
        (environment) => [environment.id, `${environment.name}（${environment.code}）`] as const,
      ),
    ),
)

const terminalRuns = computed(() =>
  runs.value.filter((run) => ['passed', 'failed', 'canceled'].includes(run.status)),
)

const riskRuns = computed(() =>
  runs.value.filter((run) => run.status === 'failed' || run.status === 'canceled').slice(0, 8),
)

const reportSummary = computed(() => {
  const totalCases = terminalRuns.value.reduce((sum, run) => sum + run.total_count, 0)
  const passedCases = terminalRuns.value.reduce((sum, run) => sum + run.passed_count, 0)
  const failedCases = terminalRuns.value.reduce((sum, run) => sum + run.failed_count, 0)
  const durationRuns = terminalRuns.value.filter((run) => run.duration_ms > 0)
  const averageDurationMs =
    durationRuns.length === 0
      ? 0
      : Math.round(
          durationRuns.reduce((sum, run) => sum + run.duration_ms, 0) / durationRuns.length,
        )

  return {
    passRate: totalCases === 0 ? 0 : Math.round((passedCases / totalCases) * 100),
    failedCases,
    averageDuration: formatDuration(averageDurationMs),
  }
})

const statusDistribution = computed(() => {
  const total = runs.value.length || 1
  return runStatusOptions.map((option) => {
    const count = runs.value.filter((run) => run.status === option.value).length
    return {
      status: option.value,
      count,
      percent: Math.round((count / total) * 100),
    }
  })
})

const trendItems = computed(() => {
  const days = Array.from({ length: 7 }, (_, index) => {
    const date = new Date()
    date.setHours(0, 0, 0, 0)
    date.setDate(date.getDate() - (6 - index))
    return {
      key: formatDateKey(date),
      label: formatTrendDate(date),
      total: 0,
      passedCases: 0,
      totalCases: 0,
    }
  })

  const dayMap = new Map(days.map((item) => [item.key, item]))
  terminalRuns.value.forEach((run) => {
    const key = formatDateKey(new Date(run.created_at))
    const item = dayMap.get(key)
    if (!item) return
    item.total += 1
    item.passedCases += run.passed_count
    item.totalCases += run.total_count
  })

  return days.map((item) => {
    const passRate =
      item.totalCases === 0 ? 0 : Math.round((item.passedCases / item.totalCases) * 100)
    return {
      ...item,
      passRate,
      height: item.total === 0 ? 0 : Math.max(10, passRate),
    }
  })
})

const selectedReportStepRequest = computed(() =>
  selectedReportStep.value
    ? stringifyJson(selectedReportStep.value.request_snapshot)
    : '请选择步骤',
)

const selectedReportStepResponse = computed(() =>
  selectedReportStep.value
    ? stringifyJson(selectedReportStep.value.response_snapshot)
    : '请选择步骤',
)

const selectedReportStepError = computed(() => selectedReportStep.value?.error_message || '-')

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

function getRunLogLevelLabel(level: RunLogLevel) {
  return runLogLevelMeta[level].label
}

function getRunLogLevelType(level: RunLogLevel) {
  return runLogLevelMeta[level].type
}

function getRunStepStatusLabel(status: RunStepStatus) {
  return runStepStatusMeta[status].label
}

function getRunStepStatusType(status: RunStepStatus) {
  return runStepStatusMeta[status].type
}

function getSuiteName(suiteId: string) {
  return suiteNameMap.value.get(suiteId) ?? '-'
}

function getEnvironmentName(environmentId: string) {
  return environmentNameMap.value.get(environmentId) ?? '-'
}

function getRunPassRate(run: TestRun) {
  if (run.total_count === 0) return 0
  return Math.round((run.passed_count / run.total_count) * 100)
}

function isRunRetryable(status: RunStatus) {
  return status === 'passed' || status === 'failed' || status === 'canceled'
}

function hasLogContext(log: TestRunLog) {
  return Object.keys(log.context).length > 0
}

function stringifyInlineJson(value: unknown) {
  return JSON.stringify(value)
}

function stringifyJson(value: unknown) {
  return JSON.stringify(value, null, 2)
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'medium',
  }).format(new Date(value))
}

function formatTrendDate(value: Date) {
  return new Intl.DateTimeFormat('zh-CN', {
    month: 'numeric',
    day: 'numeric',
  }).format(value)
}

function formatDateKey(value: Date) {
  const year = value.getFullYear()
  const month = String(value.getMonth() + 1).padStart(2, '0')
  const day = String(value.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function formatDuration(value: number) {
  if (!value) return '-'
  if (value < 1000) return `${value} ms`
  return `${(value / 1000).toFixed(1)} s`
}

function escapeCsvCell(value: string | number) {
  const text = String(value)
  if (!/[",\n]/.test(text)) {
    return text
  }
  return `"${text.replace(/"/g, '""')}"`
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
    if (!projects.value.some((project) => project.id === selectedProjectId.value)) {
      selectedProjectId.value = projects.value[0]?.id ?? ''
    }
    if (selectedProjectId.value) {
      environmentStore.setCurrentProject(selectedProjectId.value)
    }
  } finally {
    projectLoading.value = false
  }
}

async function fetchProjectMetadata() {
  if (!selectedProjectId.value) {
    suites.value = []
    environments.value = []
    return
  }

  const [suiteResponse, environmentResponse] = await Promise.all([
    listTestSuitesApi(selectedProjectId.value, { page: 1, page_size: 100 }),
    listEnvironmentsApi(selectedProjectId.value),
  ])
  suites.value = suiteResponse.data.data.items
  environments.value = environmentResponse.data.data
}

async function fetchReports() {
  if (!selectedProjectId.value) {
    runs.value = []
    return
  }

  reportLoading.value = true
  try {
    await fetchProjectMetadata()
    const response = await listTestRunsApi(selectedProjectId.value, {
      keyword: reportQuery.keyword || undefined,
      status: reportQuery.status,
      page: 1,
      page_size: 100,
    })
    runs.value = response.data.data.items
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '加载测试报告失败'))
  } finally {
    reportLoading.value = false
  }
}

async function handleProjectChange(projectId: string) {
  selectedProjectId.value = projectId
  environmentStore.setCurrentProject(projectId)
  await fetchReports()
}

function searchReports() {
  fetchReports()
}

async function refreshReports() {
  await fetchProjects()
  await fetchReports()
}

async function retryRun(run: TestRun) {
  if (!selectedProjectId.value || !isRunRetryable(run.status)) {
    return
  }

  retryingRunId.value = run.id
  try {
    const response = await retryTestRunApi(selectedProjectId.value, run.id)
    ElMessage.success('重试任务已创建')
    await fetchReports()
    openExecution(response.data.data)
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '重试执行任务失败'))
  } finally {
    retryingRunId.value = ''
  }
}

async function openReportDetail(run: TestRun) {
  if (!selectedProjectId.value) {
    return
  }

  reportDrawerVisible.value = true
  reportDetailLoading.value = true
  reportDetailTab.value = 'cases'
  selectedReportLogs.value = []
  selectedReportCase.value = null
  selectedReportSteps.value = []
  selectedReportStep.value = null
  try {
    const [detailResponse, logsResponse] = await Promise.all([
      getTestRunApi(selectedProjectId.value, run.id),
      listTestRunLogsApi(selectedProjectId.value, run.id),
    ])
    selectedReport.value = detailResponse.data.data
    selectedReportLogs.value = logsResponse.data.data
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '加载报告详情失败'))
  } finally {
    reportDetailLoading.value = false
  }
}

async function openReportStepDrawer(runCase: TestRunCase) {
  if (!selectedProjectId.value || !selectedReport.value) {
    return
  }

  selectedReportCase.value = runCase
  selectedReportStep.value = null
  selectedReportSteps.value = []
  reportStepDetailTab.value = 'request'
  reportStepDrawerVisible.value = true
  reportStepLoading.value = true
  try {
    const response = await listTestRunStepsApi(
      selectedProjectId.value,
      selectedReport.value.id,
      runCase.id,
    )
    selectedReportSteps.value = response.data.data
    selectedReportStep.value = selectedReportSteps.value[0] ?? null
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '加载步骤详情失败'))
  } finally {
    reportStepLoading.value = false
  }
}

function handleReportStepSelect(step: TestRunStep | null) {
  if (step) {
    selectedReportStep.value = step
  }
}

function exportReportsCsv() {
  const headers = ['报告编号', '状态', '套件', '环境', '通过率', '失败', '跳过', '耗时', '创建时间']
  const rows = runs.value.map((run) => [
    run.run_no,
    getRunStatusLabel(run.status),
    getSuiteName(run.suite_id),
    getEnvironmentName(run.environment_id),
    `${getRunPassRate(run)}%`,
    run.failed_count,
    run.skipped_count,
    formatDuration(run.duration_ms),
    formatDateTime(run.created_at),
  ])
  const csv = [headers, ...rows]
    .map((row) => row.map((cell) => escapeCsvCell(cell)).join(','))
    .join('\n')
  const blob = new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `test-reports-${formatDateKey(new Date())}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

function openExecution(run: TestRun) {
  router.push({
    name: 'execution',
    query: {
      project_id: run.project_id,
      suite_id: run.suite_id,
      environment_id: run.environment_id,
      run_id: run.id,
      keyword: run.run_no,
    },
  })
}

onMounted(async () => {
  await refreshReports()
})
</script>
