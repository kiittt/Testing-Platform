import { defineStore } from 'pinia'
import { ref } from 'vue'

const CURRENT_ENVIRONMENT_KEY = 'automation_platform_environment_code'
const CURRENT_ENVIRONMENT_ID_KEY = 'automation_platform_environment_id'
const CURRENT_PROJECT_KEY = 'automation_platform_project_id'

export const useEnvironmentStore = defineStore('environment', () => {
  const current = ref(localStorage.getItem(CURRENT_ENVIRONMENT_KEY) ?? 'dev')
  const currentEnvironmentId = ref(localStorage.getItem(CURRENT_ENVIRONMENT_ID_KEY) ?? '')
  const currentProjectId = ref(localStorage.getItem(CURRENT_PROJECT_KEY) ?? '')

  function setEnvironment(code: string, environmentId = '') {
    current.value = code
    localStorage.setItem(CURRENT_ENVIRONMENT_KEY, code)
    if (environmentId) {
      currentEnvironmentId.value = environmentId
      localStorage.setItem(CURRENT_ENVIRONMENT_ID_KEY, environmentId)
    }
  }

  function setCurrentProject(projectId: string) {
    currentProjectId.value = projectId
    localStorage.setItem(CURRENT_PROJECT_KEY, projectId)
  }

  function clearEnvironmentSelection() {
    currentEnvironmentId.value = ''
    localStorage.removeItem(CURRENT_ENVIRONMENT_ID_KEY)
  }

  return {
    clearEnvironmentSelection,
    current,
    currentEnvironmentId,
    currentProjectId,
    setCurrentProject,
    setEnvironment,
  }
})
