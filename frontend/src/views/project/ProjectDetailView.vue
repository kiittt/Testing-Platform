<template>
  <div class="project-detail-page">
    <el-card shadow="never">
      <template #header>
        <div class="resource-head">
          <div class="panel-title">
            <strong>{{ project?.name ?? '项目详情' }}</strong>
            <span>{{ project?.code ?? '加载项目配置、模块和成员' }}</span>
          </div>
          <el-button :icon="ArrowLeft" @click="router.push('/projects')">返回列表</el-button>
        </div>
      </template>

      <el-descriptions v-if="project" :column="3" border class="detail-summary">
        <el-descriptions-item label="项目编码">{{ project.code }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusMeta[project.status].type">
            {{ statusMeta[project.status].label }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="负责人">{{ project.owner_id || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDateTime(project.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="更新时间">
          {{ formatDateTime(project.updated_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="描述">
          {{ project.description || '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card shadow="never">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="模块" name="modules">
          <div class="tab-head">
            <div class="panel-title">
              <strong>模块维护</strong>
              <span>按项目维护业务模块和排序</span>
            </div>
            <el-button type="primary" :icon="Plus" @click="openModuleDialog()">新增模块</el-button>
          </div>

          <el-table v-loading="moduleLoading" :data="modules" stripe>
            <el-table-column prop="name" label="模块名称" min-width="180" />
            <el-table-column prop="code" label="模块编码" min-width="150" />
            <el-table-column prop="sort_order" label="排序" width="90" />
            <el-table-column prop="updated_at" label="更新时间" min-width="170">
              <template #default="{ row }">
                {{ formatDateTime(row.updated_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button link type="primary" @click="openModuleDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="deleteModule(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="成员" name="members">
          <div class="tab-head">
            <div class="panel-title">
              <strong>成员维护</strong>
              <span>维护项目内角色和测试负责人</span>
            </div>
            <el-button type="primary" :icon="Plus" @click="openMemberDialog()">新增成员</el-button>
          </div>

          <el-table v-loading="memberLoading" :data="members" stripe>
            <el-table-column prop="display_name" label="姓名" min-width="150" />
            <el-table-column prop="username" label="账号" min-width="130" />
            <el-table-column prop="email" label="邮箱" min-width="200" />
            <el-table-column prop="role_in_project" label="项目角色" min-width="130" />
            <el-table-column label="操作" width="150">
              <template #default="{ row }">
                <el-button link type="primary" @click="openMemberDialog(row)">编辑</el-button>
                <el-button link type="danger" @click="deleteMember(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog
      v-model="moduleDialogVisible"
      :title="editingModule ? '编辑模块' : '新增模块'"
      width="500px"
    >
      <el-form ref="moduleFormRef" :model="moduleForm" :rules="moduleRules" label-position="top">
        <el-form-item label="模块名称" prop="name">
          <el-input v-model="moduleForm.name" placeholder="例如：登录模块" />
        </el-form-item>
        <el-form-item label="模块编码" prop="code">
          <el-input v-model="moduleForm.code" placeholder="例如：auth" />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="moduleForm.sort_order" :min="0" class="full-width" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="moduleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="moduleSaving" @click="submitModule">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="memberDialogVisible"
      :title="editingMember ? '编辑成员' : '新增成员'"
      width="500px"
    >
      <el-form ref="memberFormRef" :model="memberForm" :rules="memberRules" label-position="top">
        <template v-if="!editingMember">
          <el-form-item label="账号" prop="username">
            <el-input v-model="memberForm.username" placeholder="例如：qa01" />
          </el-form-item>
          <el-form-item label="姓名" prop="display_name">
            <el-input v-model="memberForm.display_name" placeholder="例如：测试工程师 01" />
          </el-form-item>
          <el-form-item label="邮箱" prop="email">
            <el-input v-model="memberForm.email" placeholder="例如：qa01@example.test" />
          </el-form-item>
        </template>
        <el-form-item label="项目角色" prop="role_in_project">
          <el-select
            v-model="memberForm.role_in_project"
            class="full-width"
            allow-create
            filterable
          >
            <el-option label="负责人" value="owner" />
            <el-option label="测试负责人" value="test_lead" />
            <el-option label="测试工程师" value="tester" />
            <el-option label="成员" value="member" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="memberDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="memberSaving" @click="submitMember">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, TagProps } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import {
  createProjectMemberApi,
  createProjectModuleApi,
  deleteProjectMemberApi,
  deleteProjectModuleApi,
  getProjectApi,
  listProjectMembersApi,
  listProjectModulesApi,
  updateProjectMemberApi,
  updateProjectModuleApi,
} from '@/api/projects'
import type {
  Project,
  ProjectMember,
  ProjectMemberPayload,
  ProjectModule,
  ProjectModulePayload,
  ProjectStatus,
} from '@/types/project'

type TabName = 'modules' | 'members'
type TagType = TagProps['type']

const route = useRoute()
const router = useRouter()
const projectId = route.params.projectId as string
const activeTab = ref<TabName>('modules')

const statusMeta: Record<ProjectStatus, { label: string; type: TagType }> = {
  active: { label: '活跃', type: 'success' },
  archived: { label: '已归档', type: 'info' },
  disabled: { label: '已停用', type: 'danger' },
}

const project = ref<Project | null>(null)
const modules = ref<ProjectModule[]>([])
const members = ref<ProjectMember[]>([])
const moduleLoading = ref(false)
const memberLoading = ref(false)
const moduleSaving = ref(false)
const memberSaving = ref(false)
const moduleDialogVisible = ref(false)
const memberDialogVisible = ref(false)
const editingModule = ref<ProjectModule | null>(null)
const editingMember = ref<ProjectMember | null>(null)
const moduleFormRef = ref<FormInstance>()
const memberFormRef = ref<FormInstance>()

const moduleForm = reactive<ProjectModulePayload>({
  name: '',
  code: '',
  parent_id: null,
  sort_order: 0,
})

const memberForm = reactive<ProjectMemberPayload>({
  username: '',
  display_name: '',
  email: '',
  role_in_project: 'tester',
})

const moduleRules: FormRules<ProjectModulePayload> = {
  name: [{ required: true, message: '请输入模块名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入模块编码', trigger: 'blur' }],
}

const memberRules: FormRules<ProjectMemberPayload> = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  role_in_project: [{ required: true, message: '请选择项目角色', trigger: 'change' }],
}

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat('zh-CN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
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

async function fetchProject() {
  const response = await getProjectApi(projectId)
  project.value = response.data.data
}

async function fetchModules() {
  moduleLoading.value = true
  try {
    const response = await listProjectModulesApi(projectId)
    modules.value = response.data.data
  } finally {
    moduleLoading.value = false
  }
}

async function fetchMembers() {
  memberLoading.value = true
  try {
    const response = await listProjectMembersApi(projectId)
    members.value = response.data.data
  } finally {
    memberLoading.value = false
  }
}

function resetModuleForm() {
  moduleForm.name = ''
  moduleForm.code = ''
  moduleForm.parent_id = null
  moduleForm.sort_order = 0
  editingModule.value = null
  moduleFormRef.value?.clearValidate()
}

function openModuleDialog(module?: ProjectModule) {
  resetModuleForm()
  if (module) {
    editingModule.value = module
    moduleForm.name = module.name
    moduleForm.code = module.code
    moduleForm.parent_id = module.parent_id
    moduleForm.sort_order = module.sort_order
  }
  moduleDialogVisible.value = true
}

async function submitModule() {
  if (!moduleFormRef.value) return
  const valid = await moduleFormRef.value.validate().catch(() => false)
  if (!valid) return

  moduleSaving.value = true
  try {
    if (editingModule.value) {
      await updateProjectModuleApi(projectId, editingModule.value.id, moduleForm)
      ElMessage.success('模块已更新')
    } else {
      await createProjectModuleApi(projectId, moduleForm)
      ElMessage.success('模块已创建')
    }
    moduleDialogVisible.value = false
    await fetchModules()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存模块失败'))
  } finally {
    moduleSaving.value = false
  }
}

async function deleteModule(module: ProjectModule) {
  await ElMessageBox.confirm(`确认删除模块「${module.name}」？`, '删除确认', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteProjectModuleApi(projectId, module.id)
  ElMessage.success('模块已删除')
  await fetchModules()
}

function resetMemberForm() {
  memberForm.username = ''
  memberForm.display_name = ''
  memberForm.email = ''
  memberForm.role_in_project = 'tester'
  editingMember.value = null
  memberFormRef.value?.clearValidate()
}

function openMemberDialog(member?: ProjectMember) {
  resetMemberForm()
  if (member) {
    editingMember.value = member
    memberForm.username = member.username
    memberForm.display_name = member.display_name
    memberForm.email = member.email
    memberForm.role_in_project = member.role_in_project
  }
  memberDialogVisible.value = true
}

async function submitMember() {
  if (!memberFormRef.value) return
  const valid = await memberFormRef.value.validate().catch(() => false)
  if (!valid) return

  memberSaving.value = true
  try {
    if (editingMember.value) {
      await updateProjectMemberApi(projectId, editingMember.value.id, {
        role_in_project: memberForm.role_in_project,
      })
      ElMessage.success('成员已更新')
    } else {
      await createProjectMemberApi(projectId, memberForm)
      ElMessage.success('成员已添加')
    }
    memberDialogVisible.value = false
    await fetchMembers()
  } catch (error) {
    ElMessage.error(getErrorMessage(error, '保存成员失败'))
  } finally {
    memberSaving.value = false
  }
}

async function deleteMember(member: ProjectMember) {
  await ElMessageBox.confirm(`确认移除成员「${member.display_name}」？`, '移除确认', {
    confirmButtonText: '移除',
    cancelButtonText: '取消',
    type: 'warning',
  })
  await deleteProjectMemberApi(projectId, member.id)
  ElMessage.success('成员已移除')
  await fetchMembers()
}

onMounted(async () => {
  await fetchProject()
  await Promise.all([fetchModules(), fetchMembers()])
})
</script>
