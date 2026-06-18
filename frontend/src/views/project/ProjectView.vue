<template>
  <el-card shadow="never">
    <template #header>
      <div class="resource-head">
        <div class="panel-title">
          <strong>项目列表</strong>
          <span>项目级配置、状态和负责人</span>
        </div>
        <el-button type="primary" :icon="Plus" @click="openCreateDialog">新增项目</el-button>
      </div>
    </template>

    <el-form :model="query" class="project-toolbar" label-position="top" @submit.prevent>
      <el-form-item label="搜索">
        <el-input
          v-model="query.keyword"
          clearable
          placeholder="项目名称或编码"
          :prefix-icon="Search"
          @keyup.enter="fetchProjects"
          @clear="fetchProjects"
        />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="query.status" placeholder="全部状态" clearable @change="fetchProjects">
          <el-option label="全部" value="" />
          <el-option
            v-for="option in statusOptions"
            :key="option.value"
            :label="option.label"
            :value="option.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item class="project-toolbar-actions">
        <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
        <el-button :icon="Refresh" @click="resetSearch">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table v-loading="loading" :data="projects" stripe>
      <el-table-column prop="name" label="项目名称" min-width="170" />
      <el-table-column prop="code" label="项目编码" min-width="140" />
      <el-table-column prop="description" label="描述" min-width="190" show-overflow-tooltip>
        <template #default="{ row }">
          {{ row.description || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="updated_at" label="更新时间" min-width="160">
        <template #default="{ row }">
          {{ formatDateTime(row.updated_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="230">
        <template #default="{ row }">
          <el-button link type="primary" @click="openProjectDetail(row)">查看</el-button>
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
        @current-change="fetchProjects"
        @size-change="handlePageSizeChange"
      />
    </div>
  </el-card>

  <el-dialog
    v-model="formDialogVisible"
    :title="editingProject ? '编辑项目' : '新增项目'"
    width="520px"
    class="project-dialog"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
      <el-form-item label="项目名称" prop="name">
        <el-input v-model="form.name" maxlength="128" placeholder="例如：Web 应用回归" />
      </el-form-item>
      <el-form-item label="项目编码" prop="code">
        <el-input v-model="form.code" maxlength="64" placeholder="例如：web-regression" />
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-select v-model="form.status" class="full-width">
          <el-option
            v-for="option in statusOptions"
            :key="option.value"
            :label="option.label"
            :value="option.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="项目描述" prop="description">
        <el-input v-model="form.description" type="textarea" :rows="4" maxlength="500" />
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
  createProjectApi,
  deleteProjectApi,
  listProjectsApi,
  updateProjectApi,
  updateProjectStatusApi,
} from '@/api/projects'
import type { Project, ProjectFormPayload, ProjectStatus } from '@/types/project'

type TagType = TagProps['type']

const statusOptions: Array<{ label: string; value: ProjectStatus }> = [
  { label: '活跃', value: 'active' },
  { label: '已归档', value: 'archived' },
  { label: '已停用', value: 'disabled' },
]

const statusMeta: Record<ProjectStatus, { label: string; type: TagType }> = {
  active: { label: '活跃', type: 'success' },
  archived: { label: '已归档', type: 'info' },
  disabled: { label: '已停用', type: 'danger' },
}

const router = useRouter()
const projects = ref<Project[]>([])
const total = ref(0)
const loading = ref(false)
const saving = ref(false)
const formDialogVisible = ref(false)
const editingProject = ref<Project | null>(null)
const formRef = ref<FormInstance>()

const query = reactive({
  keyword: '',
  status: '' as ProjectStatus | '',
  page: 1,
  page_size: 10,
})

const form = reactive<ProjectFormPayload>({
  name: '',
  code: '',
  description: '',
  owner_id: null,
  status: 'active',
})

const rules: FormRules<ProjectFormPayload> = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入项目编码', trigger: 'blur' }],
  status: [{ required: true, message: '请选择项目状态', trigger: 'change' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function getStatusLabel(status: ProjectStatus) {
  return statusMeta[status].label
}

function getStatusType(status: ProjectStatus) {
  return statusMeta[status].type
}

function resetForm() {
  form.name = ''
  form.code = ''
  form.description = ''
  form.owner_id = null
  form.status = 'active'
  editingProject.value = null
  formRef.value?.clearValidate()
}

async function fetchProjects() {
  loading.value = true
  try {
    const response = await listProjectsApi({
      keyword: query.keyword || undefined,
      status: query.status,
      page: query.page,
      page_size: query.page_size,
    })
    projects.value = response.data.data.items
    total.value = response.data.data.total
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  query.page = 1
  fetchProjects()
}

function resetSearch() {
  query.keyword = ''
  query.status = ''
  query.page = 1
  fetchProjects()
}

function handlePageSizeChange() {
  query.page = 1
  fetchProjects()
}

function openCreateDialog() {
  resetForm()
  formDialogVisible.value = true
}

function openEditDialog(project: Project) {
  editingProject.value = project
  form.name = project.name
  form.code = project.code
  form.description = project.description ?? ''
  form.owner_id = project.owner_id
  form.status = project.status
  formDialogVisible.value = true
}

async function submitForm() {
  if (!formRef.value) {
    return
  }

  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  saving.value = true
  try {
    if (editingProject.value) {
      await updateProjectApi(editingProject.value.id, form)
      ElMessage.success('项目已更新')
    } else {
      await createProjectApi(form)
      ElMessage.success('项目已创建')
    }
    formDialogVisible.value = false
    await fetchProjects()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存项目失败'))
  } finally {
    saving.value = false
  }
}

function openProjectDetail(project: Project) {
  router.push(`/projects/${project.id}`)
}

async function changeStatus(project: Project, status: string | number | object) {
  if (typeof status !== 'string' || project.status === status) {
    return
  }

  try {
    await updateProjectStatusApi(project.id, status as ProjectStatus)
    ElMessage.success('状态已更新')
    await fetchProjects()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '状态更新失败'))
  }
}

async function confirmDelete(project: Project) {
  await ElMessageBox.confirm(`确认删除项目「${project.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteProjectApi(project.id)
  ElMessage.success('项目已删除')
  await fetchProjects()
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

onMounted(fetchProjects)
</script>
