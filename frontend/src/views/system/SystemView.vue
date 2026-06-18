<template>
  <ResourcePage
    title="角色权限"
    description="用户、角色、权限和审计日志"
    create-text="新增角色"
    :columns="columns"
    :rows="rows"
  />
</template>

<script setup lang="ts">
import ResourcePage from '@/views/shared/ResourcePage.vue'

const columns = [
  { prop: 'role', label: '角色' },
  { prop: 'scope', label: '权限范围' },
  { prop: 'count', label: '成员数' },
  { prop: 'status', label: '状态' },
]

const rows = [
  { role: '管理员', scope: '全局配置、成员权限、系统日志', count: 2, status: '启用' },
  { role: '测试负责人', scope: '项目、套件、报告、Mock', count: 6, status: '启用' },
]
</script>
