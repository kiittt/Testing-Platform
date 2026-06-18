import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { getCurrentUserApi, loginApi } from '@/api/auth'
import type { AuthUser, LoginPayload } from '@/types/auth'

const TOKEN_KEY = 'automation_platform_token'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) ?? '')
  const user = ref<AuthUser | null>(null)

  const isAuthenticated = computed(() => Boolean(token.value))
  const displayName = computed(() => user.value?.display_name ?? user.value?.username ?? '未登录')

  function setToken(value: string) {
    token.value = value
    localStorage.setItem(TOKEN_KEY, value)
  }

  async function login(payload: LoginPayload) {
    const response = await loginApi(payload)
    const result = response.data.data
    setToken(result.access_token)
    user.value = result.user
  }

  async function fetchCurrentUser() {
    if (!token.value) {
      user.value = null
      return null
    }

    const response = await getCurrentUserApi()
    user.value = response.data.data
    return user.value
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
  }

  return {
    displayName,
    fetchCurrentUser,
    isAuthenticated,
    login,
    logout,
    token,
    user,
  }
})
