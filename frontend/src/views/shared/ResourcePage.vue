<template>
  <el-card shadow="never">
    <template #header>
      <div class="resource-head">
        <div class="panel-title">
          <strong>{{ title }}</strong>
          <span>{{ description }}</span>
        </div>
        <el-button type="primary">{{ createText }}</el-button>
      </div>
    </template>

    <el-table :data="rows" stripe>
      <el-table-column
        v-for="column in columns"
        :key="column.prop"
        :prop="column.prop"
        :label="column.label"
        min-width="120"
      />
      <el-table-column label="操作" width="180">
        <template #default>
          <el-button link type="primary">查看</el-button>
          <el-button link type="primary">编辑</el-button>
          <el-button link type="danger">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup lang="ts">
interface ResourceColumn {
  prop: string
  label: string
}

defineProps<{
  title: string
  description: string
  createText: string
  columns: ResourceColumn[]
  rows: Record<string, string | number>[]
}>()
</script>
