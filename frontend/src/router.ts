import { createRouter, createWebHistory } from 'vue-router'

import MainLayout from './layouts/MainLayout.vue'
import { useUserStore } from './stores/user'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('./views/login/LoginView.vue'),
      meta: {
        public: true,
      },
    },
    {
      path: '/',
      component: MainLayout,
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('./views/dashboard/DashboardView.vue'),
        },
        {
          path: 'projects',
          name: 'projects',
          component: () => import('./views/project/ProjectView.vue'),
        },
        {
          path: 'projects/:projectId',
          name: 'project-detail',
          component: () => import('./views/project/ProjectDetailView.vue'),
        },
        {
          path: 'cases',
          name: 'cases',
          component: () => import('./views/case/CaseView.vue'),
        },
        {
          path: 'cases/:projectId/:caseId',
          name: 'case-detail',
          component: () => import('./views/case/CaseDetailView.vue'),
        },
        {
          path: 'suites',
          name: 'suites',
          component: () => import('./views/suite/SuiteView.vue'),
        },
        {
          path: 'execution',
          name: 'execution',
          component: () => import('./views/execution/ExecutionView.vue'),
        },
        {
          path: 'mock',
          name: 'mock',
          component: () => import('./views/mock/MockView.vue'),
        },
        {
          path: 'reports',
          name: 'reports',
          component: () => import('./views/report/ReportView.vue'),
        },
        {
          path: 'environments',
          name: 'environments',
          component: () => import('./views/environment/EnvironmentView.vue'),
        },
        {
          path: 'system',
          name: 'system',
          component: () => import('./views/system/SystemView.vue'),
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('./views/not-found/NotFoundView.vue'),
    },
  ],
})

router.beforeEach(async (to) => {
  const userStore = useUserStore()

  if (to.meta.public) {
    if (to.path === '/login' && userStore.isAuthenticated) {
      return '/dashboard'
    }
    return true
  }

  if (!userStore.isAuthenticated) {
    return {
      path: '/login',
      query: {
        redirect: to.fullPath,
      },
    }
  }

  if (!userStore.user) {
    try {
      await userStore.fetchCurrentUser()
    } catch {
      userStore.logout()
      return {
        path: '/login',
        query: {
          redirect: to.fullPath,
        },
      }
    }
  }

  return true
})

export default router
