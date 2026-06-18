<template>
  <main class="not-found">
    <el-empty description="页面不存在">
      <el-button type="primary" @click="goDashboard">返回工作台</el-button>
    </el-empty>
  </main>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

function goDashboard() {
  router.push('/dashboard')
}
</script>
