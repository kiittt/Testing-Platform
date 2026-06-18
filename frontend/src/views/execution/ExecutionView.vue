<template>
  <section class="panel-grid execution-grid">
    <el-card shadow="never">
      <template #header>
        <div class="panel-title">
          <strong>执行队列</strong>
          <span>当前套件运行结果</span>
        </div>
      </template>
      <el-table :data="cases" stripe>
        <el-table-column prop="id" label="编号" width="130" />
        <el-table-column prop="name" label="用例" />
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
          <strong>实时日志</strong>
          <span>后续接入 Celery Worker</span>
        </div>
      </template>
      <pre class="log-panel">
[INFO] RUN-0001 创建执行任务
[INFO] 加载测试套件：登录与权限校验
[ERROR] TC-AUTH-003 断言失败
      </pre>
    </el-card>
  </section>
</template>

<script setup lang="ts">
const cases = [
  { id: 'TC-AUTH-001', name: '手机号验证码登录成功', status: '通过' },
  { id: 'TC-AUTH-003', name: '普通用户访问管理员接口', status: '失败' },
]
</script>
