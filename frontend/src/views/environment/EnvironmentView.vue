<template>
  <div class="environment-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>环境列表</strong>
            <span>按项目维护域名、状态和变量配置</span>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            :disabled="!selectedProjectId"
            @click="openEnvironmentDialog()"
          >
            新增环境
          </el-button>
        </div>
      </template>

      <el-form class="environment-toolbar" label-position="top" @submit.prevent>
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
        <el-form-item class="environment-toolbar-actions">
          <el-button :icon="Refresh" @click="refreshAll">刷新</el-button>
        </el-form-item>
      </el-form>

      <el-table
        v-loading="environmentLoading"
        :data="environments"
        stripe
        highlight-current-row
        :current-row-key="selectedEnvironmentId"
        row-key="id"
        @current-change="handleEnvironmentSelect"
      >
        <el-table-column prop="name" label="环境" min-width="150" />
        <el-table-column prop="code" label="编码" min-width="120" />
        <el-table-column prop="base_url" label="基础域名" min-width="240" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="getEnvironmentStatusType(row.status)">
              {{ getEnvironmentStatusLabel(row.status) }}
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
            <el-button link type="primary" @click.stop="selectEnvironment(row)">变量</el-button>
            <el-button link type="primary" @click.stop="openEnvironmentDialog(row)">编辑</el-button>
            <el-dropdown
              trigger="click"
              @command="(status: string | number | object) => changeEnvironmentStatus(row, status)"
            >
              <el-button link type="primary" @click.stop>状态</el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item
                    v-for="option in environmentStatusOptions"
                    :key="option.value"
                    :command="option.value"
                    :disabled="row.status === option.value"
                  >
                    {{ option.label }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button link type="danger" @click.stop="deleteEnvironment(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>变量维护</strong>
            <span>{{ selectedEnvironment ? selectedEnvironment.name : '选择环境后维护变量' }}</span>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            :disabled="!selectedEnvironment"
            @click="openVariableDialog()"
          >
            新增变量
          </el-button>
        </div>
      </template>

      <el-empty v-if="!selectedEnvironment" description="请选择一个环境" />
      <el-table v-else v-loading="variableLoading" :data="variables" stripe>
        <el-table-column prop="key" label="变量名" min-width="170" />
        <el-table-column prop="value" label="变量值" min-width="220" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="variable-value">{{ row.value || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="is_secret" label="敏感" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_secret ? 'warning' : 'info'">
              {{ row.is_secret ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="说明" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.description || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" min-width="170">
          <template #default="{ row }">
            {{ formatDateTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130">
          <template #default="{ row }">
            <el-button link type="primary" @click="openVariableDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="deleteVariable(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="environmentDialogVisible"
      :title="editingEnvironment ? '编辑环境' : '新增环境'"
      width="540px"
    >
      <el-form
        ref="environmentFormRef"
        :model="environmentForm"
        :rules="environmentRules"
        label-position="top"
      >
        <el-form-item label="环境名称" prop="name">
          <el-input v-model="environmentForm.name" maxlength="64" placeholder="例如：测试环境" />
        </el-form-item>
        <el-form-item label="环境编码" prop="code">
          <el-input v-model="environmentForm.code" maxlength="64" placeholder="例如：test" />
        </el-form-item>
        <el-form-item label="基础域名" prop="base_url">
          <el-input
            v-model="environmentForm.base_url"
            maxlength="255"
            placeholder="例如：https://test-api.example.test"
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="environmentForm.status" class="full-width">
            <el-option
              v-for="option in environmentStatusOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="说明" prop="description">
          <el-input v-model="environmentForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="environmentDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="environmentSaving" @click="submitEnvironment">
          保存
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="variableDialogVisible"
      :title="editingVariable ? '编辑变量' : '新增变量'"
      width="540px"
    >
      <el-form
        ref="variableFormRef"
        :model="variableForm"
        :rules="variableRules"
        label-position="top"
      >
        <el-form-item label="变量名" prop="key">
          <el-input v-model="variableForm.key" maxlength="128" placeholder="例如：API_TOKEN" />
        </el-form-item>
        <el-form-item label="变量值" prop="value">
          <el-input
            v-model="variableForm.value"
            type="textarea"
            :rows="4"
            placeholder="敏感变量保存后会在接口返回中脱敏"
          />
        </el-form-item>
        <el-form-item label="敏感变量" prop="is_secret">
          <el-switch
            v-model="variableForm.is_secret"
            active-text="脱敏"
            inactive-text="明文"
            inline-prompt
          />
        </el-form-item>
        <el-form-item label="说明" prop="description">
          <el-input v-model="variableForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="variableDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="variableSaving" @click="submitVariable">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { Plus, Refresh } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'

import {
  createEnvironmentApi,
  createEnvironmentVariableApi,
  deleteEnvironmentApi,
  deleteEnvironmentVariableApi,
  listEnvironmentVariablesApi,
  listEnvironmentsApi,
  listProjectsApi,
  updateEnvironmentApi,
  updateEnvironmentStatusApi,
  updateEnvironmentVariableApi,
} from '@/api/projects'
import { useEnvironmentStore } from '@/stores/environment'
import type {
  Environment,
  EnvironmentPayload,
  EnvironmentStatus,
  EnvironmentVariable,
  EnvironmentVariablePayload,
  Project,
} from '@/types/project'

type TagType = TagProps['type']

const environmentStore = useEnvironmentStore()

const environmentStatusOptions: Array<{ label: string; value: EnvironmentStatus }> = [
  { label: '活跃', value: 'active' },
  { label: '只读', value: 'readonly' },
  { label: '停用', value: 'disabled' },
]

const environmentStatusMeta: Record<EnvironmentStatus, { label: string; type: TagType }> = {
  active: { label: '活跃', type: 'success' },
  readonly: { label: '只读', type: 'warning' },
  disabled: { label: '停用', type: 'danger' },
}

const projects = ref<Project[]>([])
const environments = ref<Environment[]>([])
const variables = ref<EnvironmentVariable[]>([])
const selectedProjectId = ref(environmentStore.currentProjectId)
const selectedEnvironmentId = ref(environmentStore.currentEnvironmentId)
const projectLoading = ref(false)
const environmentLoading = ref(false)
const variableLoading = ref(false)
const environmentSaving = ref(false)
const variableSaving = ref(false)
const environmentDialogVisible = ref(false)
const variableDialogVisible = ref(false)
const editingEnvironment = ref<Environment | null>(null)
const editingVariable = ref<EnvironmentVariable | null>(null)
const environmentFormRef = ref<FormInstance>()
const variableFormRef = ref<FormInstance>()

const selectedEnvironment = computed(
  () => environments.value.find((item) => item.id === selectedEnvironmentId.value) ?? null,
)

const environmentForm = reactive<EnvironmentPayload>({
  name: '',
  code: '',
  base_url: '',
  description: '',
  status: 'active',
})

const variableForm = reactive<EnvironmentVariablePayload>({
  key: '',
  value: '',
  is_secret: false,
  description: '',
})

const environmentRules: FormRules<EnvironmentPayload> = {
  name: [{ required: true, message: '请输入环境名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入环境编码', trigger: 'blur' }],
  base_url: [{ required: true, message: '请输入基础域名', trigger: 'blur' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }],
}

const variableRules: FormRules<EnvironmentVariablePayload> = {
  key: [{ required: true, message: '请输入变量名', trigger: 'blur' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function getEnvironmentStatusLabel(status: EnvironmentStatus) {
  return environmentStatusMeta[status].label
}

function getEnvironmentStatusType(status: EnvironmentStatus) {
  return environmentStatusMeta[status].type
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
    variables.value = []
    selectedEnvironmentId.value = ''
    environmentStore.clearEnvironmentSelection()
    return
  }

  environmentLoading.value = true
  try {
    const response = await listEnvironmentsApi(selectedProjectId.value)
    environments.value = response.data.data

    const selectedExists = environments.value.some(
      (item) => item.id === selectedEnvironmentId.value,
    )
    if (!selectedExists) {
      selectedEnvironmentId.value = environments.value[0]?.id ?? ''
    }

    const currentEnvironment = selectedEnvironment.value
    if (currentEnvironment) {
      environmentStore.setEnvironment(currentEnvironment.code, currentEnvironment.id)
      await fetchVariables()
    } else {
      variables.value = []
      environmentStore.clearEnvironmentSelection()
    }
  } finally {
    environmentLoading.value = false
  }
}

async function fetchVariables() {
  if (!selectedProjectId.value || !selectedEnvironmentId.value) {
    variables.value = []
    return
  }

  variableLoading.value = true
  try {
    const response = await listEnvironmentVariablesApi(
      selectedProjectId.value,
      selectedEnvironmentId.value,
    )
    variables.value = response.data.data
  } finally {
    variableLoading.value = false
  }
}

async function refreshAll() {
  await fetchProjects()
  await fetchEnvironments()
}

async function handleProjectChange(projectId: string) {
  selectedProjectId.value = projectId
  environmentStore.setCurrentProject(projectId)
  selectedEnvironmentId.value = ''
  environmentStore.clearEnvironmentSelection()
  await fetchEnvironments()
}

function handleEnvironmentSelect(environment: Environment | null) {
  if (environment) {
    selectEnvironment(environment)
  }
}

async function selectEnvironment(environment: Environment) {
  selectedEnvironmentId.value = environment.id
  environmentStore.setEnvironment(environment.code, environment.id)
  await fetchVariables()
}

function resetEnvironmentForm() {
  environmentForm.name = ''
  environmentForm.code = ''
  environmentForm.base_url = ''
  environmentForm.description = ''
  environmentForm.status = 'active'
  editingEnvironment.value = null
  environmentFormRef.value?.clearValidate()
}

function openEnvironmentDialog(environment?: Environment) {
  resetEnvironmentForm()
  if (environment) {
    editingEnvironment.value = environment
    environmentForm.name = environment.name
    environmentForm.code = environment.code
    environmentForm.base_url = environment.base_url
    environmentForm.description = environment.description ?? ''
    environmentForm.status = environment.status
  }
  environmentDialogVisible.value = true
}

async function submitEnvironment() {
  if (!environmentFormRef.value || !selectedProjectId.value) {
    return
  }

  const valid = await environmentFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  environmentSaving.value = true
  try {
    if (editingEnvironment.value) {
      await updateEnvironmentApi(
        selectedProjectId.value,
        editingEnvironment.value.id,
        environmentForm,
      )
      ElMessage.success('环境已更新')
    } else {
      const response = await createEnvironmentApi(selectedProjectId.value, environmentForm)
      selectedEnvironmentId.value = response.data.data.id
      ElMessage.success('环境已创建')
    }
    environmentDialogVisible.value = false
    await fetchEnvironments()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存环境失败'))
  } finally {
    environmentSaving.value = false
  }
}

async function changeEnvironmentStatus(environment: Environment, status: string | number | object) {
  if (!selectedProjectId.value || typeof status !== 'string' || environment.status === status) {
    return
  }

  try {
    await updateEnvironmentStatusApi(
      selectedProjectId.value,
      environment.id,
      status as EnvironmentStatus,
    )
    ElMessage.success('状态已更新')
    await fetchEnvironments()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '状态更新失败'))
  }
}

async function deleteEnvironment(environment: Environment) {
  if (!selectedProjectId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除环境「${environment.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteEnvironmentApi(selectedProjectId.value, environment.id)
  ElMessage.success('环境已删除')
  if (selectedEnvironmentId.value === environment.id) {
    selectedEnvironmentId.value = ''
    environmentStore.clearEnvironmentSelection()
  }
  await fetchEnvironments()
}

function resetVariableForm() {
  variableForm.key = ''
  variableForm.value = ''
  variableForm.is_secret = false
  variableForm.description = ''
  editingVariable.value = null
  variableFormRef.value?.clearValidate()
}

function openVariableDialog(variable?: EnvironmentVariable) {
  resetVariableForm()
  if (variable) {
    editingVariable.value = variable
    variableForm.key = variable.key
    variableForm.value = variable.is_secret ? '' : variable.value
    variableForm.is_secret = variable.is_secret
    variableForm.description = variable.description ?? ''
  }
  variableDialogVisible.value = true
}

async function submitVariable() {
  if (!variableFormRef.value || !selectedProjectId.value || !selectedEnvironmentId.value) {
    return
  }

  const valid = await variableFormRef.value.validate().catch(() => false)
  if (!valid) {
    return
  }

  variableSaving.value = true
  try {
    if (editingVariable.value) {
      await updateEnvironmentVariableApi(
        selectedProjectId.value,
        selectedEnvironmentId.value,
        editingVariable.value.id,
        variableForm,
      )
      ElMessage.success('变量已更新')
    } else {
      await createEnvironmentVariableApi(
        selectedProjectId.value,
        selectedEnvironmentId.value,
        variableForm,
      )
      ElMessage.success('变量已创建')
    }
    variableDialogVisible.value = false
    await fetchVariables()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存变量失败'))
  } finally {
    variableSaving.value = false
  }
}

async function deleteVariable(variable: EnvironmentVariable) {
  if (!selectedProjectId.value || !selectedEnvironmentId.value) {
    return
  }

  await ElMessageBox.confirm(`确认删除变量「${variable.key}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteEnvironmentVariableApi(
    selectedProjectId.value,
    selectedEnvironmentId.value,
    variable.id,
  )
  ElMessage.success('变量已删除')
  await fetchVariables()
}

onMounted(async () => {
  await refreshAll()
})
</script>
