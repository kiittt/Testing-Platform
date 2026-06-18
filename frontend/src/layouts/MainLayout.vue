<template>
  <el-container class="app-shell">
    <el-aside class="sidebar" width="304px">
      <div class="brand">
        <div class="brand-mark">AT</div>
        <div>
          <h1>自动化测试平台</h1>
          <p>MVP Console</p>
        </div>
      </div>

      <el-menu :default-active="route.path" router class="main-menu">
        <el-menu-item v-for="menu in mainMenus" :key="menu.path" :index="menu.path">
          <el-icon><component :is="menu.icon" /></el-icon>
          <span>{{ menu.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container class="main">
      <el-header class="topbar" height="auto">
        <div class="title-block">
          <div class="eyebrow">{{ layout.activeMenu.subtitle }}</div>
          <h2>{{ layout.activeMenu.title }}</h2>
        </div>
        <div class="top-actions">
          <el-segmented
            :model-value="environment.current"
            :options="environmentOptions"
            @update:model-value="handleEnvironmentChange"
          />
          <el-button :icon="Refresh">重置</el-button>
          <el-button type="primary" :icon="VideoPlay">运行套件</el-button>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <el-button :icon="User">
              {{ userStore.displayName }}
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="content-area">
        <RouterView />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { Refresh, User, VideoPlay } from '@element-plus/icons-vue'
import { useRoute, useRouter } from 'vue-router'

import { mainMenus } from '@/config/menu'
import { useEnvironmentStore } from '@/stores/environment'
import { useLayoutStore } from '@/stores/layout'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const layout = useLayoutStore()
const environment = useEnvironmentStore()
const userStore = useUserStore()

const environmentOptions = [
  { label: 'Dev', value: 'dev' },
  { label: 'Test', value: 'test' },
  { label: 'Prod', value: 'prod' },
]

function handleEnvironmentChange(value: string | number | boolean) {
  environment.setEnvironment(String(value))
}

function handleUserCommand(command: string | number | object) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>
