import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'

import { findMenuByPath } from '@/config/menu'

export const useLayoutStore = defineStore('layout', () => {
  const sidebarCollapsed = ref(false)
  const route = useRoute()

  const activeMenu = computed(() => findMenuByPath(route.path))

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  return {
    activeMenu,
    sidebarCollapsed,
    toggleSidebar,
  }
})
