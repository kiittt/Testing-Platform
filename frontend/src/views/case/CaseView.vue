<template>
  <el-card shadow="never">
    <template #header>
      <div class="resource-head">
        <div class="panel-title">
          <strong>用例列表</strong>
          <span>接口用例、UI 用例、优先级和状态维护</span>
        </div>
        <el-button
          type="primary"
          :icon="Plus"
          :disabled="!selectedProjectId"
          @click="openCreateDialog"
        >
          新增用例
        </el-button>
      </div>
    </template>

    <el-form class="case-toolbar" label-position="top" @submit.prevent>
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
          placeholder="用例名称或描述"
          :prefix-icon="Search"
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
      </el-form-item>
      <el-form-item label="模块">
        <el-select
          v-model="query.module_id"
          class="full-width"
          clearable
          placeholder="全部模块"
          @change="handleSearch"
        >
          <el-option
            v-for="module in modules"
            :key="module.id"
            :label="module.name"
            :value="module.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="类型">
        <el-select
          v-model="query.case_type"
          class="full-width"
          clearable
          placeholder="全部类型"
          @change="handleSearch"
        >
          <el-option v-for="option in caseTypeOptions" :key="option.value" v-bind="option" />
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
          <el-option v-for="option in statusOptions" :key="option.value" v-bind="option" />
        </el-select>
      </el-form-item>
      <el-form-item class="case-toolbar-actions">
        <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
        <el-button :icon="Refresh" @click="resetSearch">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table v-loading="loading" :data="cases" stripe>
      <el-table-column prop="name" label="用例名称" min-width="190" show-overflow-tooltip />
      <el-table-column prop="case_type" label="类型" width="100">
        <template #default="{ row }">
          <el-tag :type="getCaseType(row.case_type).type">
            {{ getCaseType(row.case_type).label }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="module_id" label="模块" min-width="130">
        <template #default="{ row }">
          {{ getModuleName(row.module_id) }}
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="100">
        <template #default="{ row }">
          <el-tag :type="getPriorityType(row.priority)">{{ row.priority }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="getStatusMeta(row.status).type">
            {{ getStatusMeta(row.status).label }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="tags" label="标签" min-width="180">
        <template #default="{ row }">
          <div class="tag-list">
            <el-tag v-for="tag in row.tags" :key="tag" size="small" type="info">
              {{ tag }}
            </el-tag>
            <span v-if="row.tags.length === 0">-</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="updated_at" label="更新时间" min-width="170">
        <template #default="{ row }">
          {{ formatDateTime(row.updated_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="250">
        <template #default="{ row }">
          <el-button link type="primary" @click="openCaseDetail(row)">查看</el-button>
          <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
          <el-dropdown
            trigger="click"
            @command="(status: string | number | object) => changeStatus(row, status)"
          >
            <el-button link type="primary">状态</el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item
                  v-for="option in statusOptions"
                  :key="option.value"
                  :command="option.value"
                  :disabled="row.status === option.value"
                >
                  {{ option.label }}
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button link type="danger" @click="confirmDelete(row)">删除</el-button>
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
        @current-change="fetchCases"
        @size-change="handlePageSizeChange"
      />
    </div>
  </el-card>

  <el-dialog
    v-model="formDialogVisible"
    :title="editingCase ? '编辑用例' : '新增用例'"
    width="620px"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
      <el-form-item label="用例名称" prop="name">
        <el-input v-model="form.name" maxlength="255" placeholder="例如：登录接口成功" />
      </el-form-item>
      <el-form-item label="所属模块" prop="module_id">
        <el-select v-model="form.module_id" class="full-width" clearable placeholder="不指定模块">
          <el-option
            v-for="module in modules"
            :key="module.id"
            :label="module.name"
            :value="module.id"
          />
        </el-select>
      </el-form-item>
      <div class="case-form-grid">
        <el-form-item label="用例类型" prop="case_type">
          <el-select v-model="form.case_type" class="full-width">
            <el-option v-for="option in caseTypeOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="form.priority" class="full-width">
            <el-option v-for="option in priorityOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" class="full-width">
            <el-option v-for="option in statusOptions" :key="option.value" v-bind="option" />
          </el-select>
        </el-form-item>
      </div>
      <el-form-item label="标签" prop="tags">
        <el-select
          v-model="form.tags"
          class="full-width"
          multiple
          filterable
          allow-create
          default-first-option
          placeholder="输入后回车创建标签"
        >
          <el-option v-for="tag in tagOptions" :key="tag" :label="tag" :value="tag" />
        </el-select>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" type="textarea" :rows="4" maxlength="1000" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="formDialogVisible = false">取消</el-button>
      <el-button type="primary" :loading="saving" @click="submitForm">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { Plus, Refresh, Search } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import {
  createTestCaseApi,
  deleteTestCaseApi,
  listProjectModulesApi,
  listProjectsApi,
  listTestCasesApi,
  updateTestCaseApi,
  updateTestCaseStatusApi,
} from '@/api/projects'
import type {
  CasePriority,
  CaseStatus,
  CaseType,
  Project,
  ProjectModule,
  TestCase,
  TestCasePayload,
} from '@/types/project'

type TagType = TagProps['type']

const caseTypeOptions: Array<{ label: string; value: CaseType }> = [
  { label: '接口', value: 'api' },
  { label: 'UI', value: 'ui' },
  { label: '混合', value: 'mixed' },
]

const priorityOptions: Array<{ label: string; value: CasePriority }> = [
  { label: 'P0', value: 'P0' },
  { label: 'P1', value: 'P1' },
  { label: 'P2', value: 'P2' },
]

const statusOptions: Array<{ label: string; value: CaseStatus }> = [
  { label: '草稿', value: 'draft' },
  { label: '启用', value: 'active' },
  { label: '停用', value: 'disabled' },
]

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

const tagOptions = ['auth', 'smoke', 'regression', 'api', 'ui']

const projects = ref<Project[]>([])
const modules = ref<ProjectModule[]>([])
const cases = ref<TestCase[]>([])
const router = useRouter()
const total = ref(0)
const selectedProjectId = ref('')
const projectLoading = ref(false)
const moduleLoading = ref(false)
const loading = ref(false)
const saving = ref(false)
const formDialogVisible = ref(false)
const editingCase = ref<TestCase | null>(null)
const formRef = ref<FormInstance>()

const query = reactive({
  keyword: '',
  module_id: '',
  case_type: '' as CaseType | '',
  priority: '' as CasePriority | '',
  status: '' as CaseStatus | '',
  page: 1,
  page_size: 10,
})

const form = reactive<TestCasePayload>({
  name: '',
  module_id: null,
  case_type: 'api',
  priority: 'P1',
  status: 'draft',
  owner_id: null,
  tags: [],
  description: '',
})

const rules: FormRules<TestCasePayload> = {
  name: [{ required: true, message: '请输入用例名称', trigger: 'blur' }],
  case_type: [{ required: true, message: '请选择用例类型', trigger: 'change' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function getCaseType(type: CaseType) {
  return caseTypeMeta[type]
}

function getPriorityType(priority: CasePriority): TagType {
  if (priority === 'P0') return 'danger'
  if (priority === 'P1') return 'warning'
  return 'info'
}

function getStatusMeta(status: CaseStatus) {
  return statusMeta[status]
}

function getModuleName(moduleId: string | null) {
  if (!moduleId) return '-'
  return modules.value.find((module) => module.id === moduleId)?.name ?? '-'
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
    }
  } finally {
    projectLoading.value = false
  }
}

async function fetchModules() {
  if (!selectedProjectId.value) {
    modules.value = []
    return
  }

  moduleLoading.value = true
  try {
    const response = await listProjectModulesApi(selectedProjectId.value)
    modules.value = response.data.data
  } finally {
    moduleLoading.value = false
  }
}

async function fetchCases() {
  if (!selectedProjectId.value) {
    cases.value = []
    total.value = 0
    return
  }

  loading.value = true
  try {
    const response = await listTestCasesApi(selectedProjectId.value, {
      keyword: query.keyword || undefined,
      module_id: query.module_id || undefined,
      case_type: query.case_type,
      priority: query.priority,
      status: query.status,
      page: query.page,
      page_size: query.page_size,
    })
    cases.value = response.data.data.items
    total.value = response.data.data.total
  } finally {
    loading.value = false
  }
}

async function refreshPage() {
  await fetchProjects()
  await fetchModules()
  await fetchCases()
}

async function handleProjectChange() {
  query.page = 1
  query.module_id = ''
  await fetchModules()
  await fetchCases()
}

function handleSearch() {
  query.page = 1
  fetchCases()
}

function resetSearch() {
  query.keyword = ''
  query.module_id = ''
  query.case_type = ''
  query.priority = ''
  query.status = ''
  query.page = 1
  fetchCases()
}

function handlePageSizeChange() {
  query.page = 1
  fetchCases()
}

function resetForm() {
  form.name = ''
  form.module_id = null
  form.case_type = 'api'
  form.priority = 'P1'
  form.status = 'draft'
  form.owner_id = null
  form.tags = []
  form.description = ''
  editingCase.value = null
  formRef.value?.clearValidate()
}

function openCreateDialog() {
  resetForm()
  formDialogVisible.value = true
}

function openEditDialog(testCase: TestCase) {
  editingCase.value = testCase
  form.name = testCase.name
  form.module_id = testCase.module_id
  form.case_type = testCase.case_type
  form.priority = testCase.priority
  form.status = testCase.status
  form.owner_id = testCase.owner_id
  form.tags = [...testCase.tags]
  form.description = testCase.description ?? ''
  formDialogVisible.value = true
}

function openCaseDetail(testCase: TestCase) {
  if (!selectedProjectId.value) {
    return
  }
  router.push(`/cases/${selectedProjectId.value}/${testCase.id}`)
}

async function submitForm() {
  if (!formRef.value || !selectedProjectId.value) {
    return
  }

  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  saving.value = true
  try {
    if (editingCase.value) {
      await updateTestCaseApi(selectedProjectId.value, editingCase.value.id, form)
      ElMessage.success('用例已更新')
    } else {
      await createTestCaseApi(selectedProjectId.value, form)
      ElMessage.success('用例已创建')
    }
    formDialogVisible.value = false
    await fetchCases()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存用例失败'))
  } finally {
    saving.value = false
  }
}

async function changeStatus(testCase: TestCase, status: string | number | object) {
  if (!selectedProjectId.value || typeof status !== 'string' || testCase.status === status) {
    return
  }

  try {
    await updateTestCaseStatusApi(selectedProjectId.value, testCase.id, status as CaseStatus)
    ElMessage.success('状态已更新')
    await fetchCases()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '状态更新失败'))
  }
}

async function confirmDelete(testCase: TestCase) {
  if (!selectedProjectId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除用例「${testCase.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteTestCaseApi(selectedProjectId.value, testCase.id)
  ElMessage.success('用例已删除')
  await fetchCases()
}

onMounted(refreshPage)
</script>
