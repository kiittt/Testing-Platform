<template>
  <section class="page-grid">
    <el-card class="metric-card" shadow="never">
      <span>总体通过率</span>
      <strong>82%</strong>
    </el-card>
    <el-card class="metric-card" shadow="never">
      <span>自动化用例</span>
      <strong>128</strong>
    </el-card>
    <el-card class="metric-card" shadow="never">
      <span>今日执行</span>
      <strong>16</strong>
    </el-card>
    <el-card class="metric-card" shadow="never">
      <span>待处理失败</span>
      <strong>7</strong>
    </el-card>
  </section>

  <section class="panel-grid">
    <el-card shadow="never">
      <template #header>
        <div class="panel-title">
          <strong>最近执行</strong>
          <span>套件运行状态</span>
        </div>
      </template>
      <el-table :data="recentRuns" stripe>
        <el-table-column prop="suite" label="套件" />
        <el-table-column prop="env" label="环境" width="100" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.status === '通过' ? 'success' : 'danger'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="panel-title">
          <strong>失败队列</strong>
          <span>优先处理阻塞项</span>
        </div>
      </template>
      <el-table :data="failedCases" stripe>
        <el-table-column prop="caseName" label="用例" />
        <el-table-column prop="priority" label="级别" width="90" />
      </el-table>
    </el-card>
  </section>
</template>

<script setup lang="ts">
const recentRuns = [
  { suite: '登录与权限校验', env: 'Dev', status: '失败' },
  { suite: '订单创建与支付回调', env: 'Test', status: '通过' },
  { suite: '资料维护与安全策略', env: 'Dev', status: '失败' },
]

const failedCases = [
  { caseName: '普通用户访问管理员接口', priority: 'P0' },
  { caseName: '绑定邮箱触发验证邮件', priority: 'P1' },
]
</script>
