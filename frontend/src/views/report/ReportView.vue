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
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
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
  </div>
</template>

<script setup lang="ts">
import { Refresh, RefreshRight, Search, VideoPlay } from '@element-plus/icons-vue'
import type { TagProps } from 'element-plus'
import { ElMessage } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import {
  listEnvironmentsApi,
  listProjectsApi,
  listTestRunsApi,
  listTestSuitesApi,
  retryTestRunApi,
} from '@/api/projects'
import { useEnvironmentStore } from '@/stores/environment'
import type { Environment, Project, RunStatus, TestRun, TestSuite } from '@/types/project'

type TagType = TagProps['type']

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

const projects = ref<Project[]>([])
const suites = ref<TestSuite[]>([])
const environments = ref<Environment[]>([])
const runs = ref<TestRun[]>([])
const selectedProjectId = ref(environmentStore.currentProjectId)
const projectLoading = ref(false)
const reportLoading = ref(false)
const retryingRunId = ref('')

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

function getRunStatusLabel(status: RunStatus) {
  return runStatusMeta[status].label
}

function getRunStatusType(status: RunStatus) {
  return runStatusMeta[status].type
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
