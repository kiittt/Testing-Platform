import {
  Aim,
  Connection,
  DataAnalysis,
  Finished,
  Grid,
  House,
  Operation,
  Setting,
  VideoPlay,
} from '@element-plus/icons-vue'
import type { Component } from 'vue'

export interface MenuItem {
  path: string
  title: string
  subtitle: string
  icon: Component
}

export const mainMenus: MenuItem[] = [
  {
    path: '/dashboard',
    title: '工作台',
    subtitle: '质量概览与待处理事项',
    icon: House,
  },
  {
    path: '/projects',
    title: '项目管理',
    subtitle: '项目、模块与负责人',
    icon: Grid,
  },
  {
    path: '/cases',
    title: '用例库',
    subtitle: '用例、步骤、变量与断言',
    icon: Finished,
  },
  {
    path: '/suites',
    title: '测试套件',
    subtitle: '冒烟、回归与自定义编排',
    icon: Operation,
  },
  {
    path: '/execution',
    title: '执行中心',
    subtitle: '运行任务、实时日志与结果',
    icon: VideoPlay,
  },
  {
    path: '/mock',
    title: 'Mock 管理',
    subtitle: '接口响应、规则与异常场景',
    icon: Connection,
  },
  {
    path: '/reports',
    title: '测试报告',
    subtitle: '趋势、失败分析与导出',
    icon: DataAnalysis,
  },
  {
    path: '/environments',
    title: '环境管理',
    subtitle: '域名、变量、Header 与 Token',
    icon: Aim,
  },
  {
    path: '/system',
    title: '系统设置',
    subtitle: '用户、角色、权限与审计',
    icon: Setting,
  },
]

export function findMenuByPath(path: string): MenuItem {
  return mainMenus.find((menu) => path.startsWith(menu.path)) ?? mainMenus[0]
}
