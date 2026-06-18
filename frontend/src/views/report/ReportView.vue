<template>
  <ResourcePage
    title="最近报告"
    description="执行报告、趋势和失败分析"
    create-text="生成报告"
    :columns="columns"
    :rows="rows"
  />
</template>

<script setup lang="ts">
import ResourcePage from '@/views/shared/ResourcePage.vue'

const columns = [
  { prop: 'name', label: '报告' },
  { prop: 'project', label: '项目' },
  { prop: 'rate', label: '通过率' },
  { prop: 'failed', label: '失败' },
  { prop: 'status', label: '状态' },
]

const rows = [
  { name: '登录与权限校验报告', project: 'Web 应用回归', rate: '75%', failed: 1, status: '待复核' },
  {
    name: '订单创建与支付回调报告',
    project: '交易链路',
    rate: '100%',
    failed: 0,
    status: '已归档',
  },
]
</script>
