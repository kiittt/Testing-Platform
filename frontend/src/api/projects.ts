import { request } from '@/utils/request'
import type { ApiResponse, PageResult } from '@/types/api'
import type {
  CaseStatus,
  Environment,
  EnvironmentPayload,
  EnvironmentStatus,
  EnvironmentVariable,
  EnvironmentVariablePayload,
  MockEndpoint,
  MockEndpointListParams,
  MockEndpointPayload,
  MockEndpointStatus,
  MockMethod,
  MockRule,
  MockRulePayload,
  Project,
  ProjectFormPayload,
  ProjectListParams,
  ProjectMember,
  ProjectMemberPayload,
  ProjectModule,
  ProjectModulePayload,
  ProjectStatus,
  SuitePriority,
  SuiteStatus,
  SuiteType,
  TestCase,
  TestCaseListParams,
  TestCasePayload,
  TestCaseStep,
  TestCaseStepPayload,
  TestRun,
  TestRunCase,
  TestRunCreatePayload,
  TestRunDetail,
  TestRunListParams,
  TestRunLog,
  TestRunStep,
  TestSuite,
  TestSuiteCase,
  TestSuiteCasePayload,
  TestSuiteCaseUpdatePayload,
  TestSuiteListParams,
  TestSuitePayload,
} from '@/types/project'

export function listProjectsApi(params: ProjectListParams) {
  return request.get<ApiResponse<PageResult<Project>>>('/projects', {
    params: {
      page: params.page,
      page_size: params.page_size,
      ...(params.keyword ? { keyword: params.keyword } : {}),
      ...(params.status ? { status: params.status } : {}),
    },
  })
}

export function createProjectApi(payload: ProjectFormPayload) {
  return request.post<ApiResponse<Project>>('/projects', payload)
}

export function getProjectApi(projectId: string) {
  return request.get<ApiResponse<Project>>(`/projects/${projectId}`)
}

export function updateProjectApi(projectId: string, payload: ProjectFormPayload) {
  return request.put<ApiResponse<Project>>(`/projects/${projectId}`, payload)
}

export function updateProjectStatusApi(projectId: string, status: ProjectStatus) {
  return request.patch<ApiResponse<Project>>(`/projects/${projectId}/status`, { status })
}

export function deleteProjectApi(projectId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}`)
}

export function listProjectModulesApi(projectId: string) {
  return request.get<ApiResponse<ProjectModule[]>>(`/projects/${projectId}/modules`)
}

export function createProjectModuleApi(projectId: string, payload: ProjectModulePayload) {
  return request.post<ApiResponse<ProjectModule>>(`/projects/${projectId}/modules`, payload)
}

export function updateProjectModuleApi(
  projectId: string,
  moduleId: string,
  payload: ProjectModulePayload,
) {
  return request.put<ApiResponse<ProjectModule>>(
    `/projects/${projectId}/modules/${moduleId}`,
    payload,
  )
}

export function deleteProjectModuleApi(projectId: string, moduleId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/modules/${moduleId}`)
}

export function listProjectMembersApi(projectId: string) {
  return request.get<ApiResponse<ProjectMember[]>>(`/projects/${projectId}/members`)
}

export function createProjectMemberApi(projectId: string, payload: ProjectMemberPayload) {
  return request.post<ApiResponse<ProjectMember>>(`/projects/${projectId}/members`, payload)
}

export function updateProjectMemberApi(
  projectId: string,
  memberId: string,
  payload: Pick<ProjectMemberPayload, 'role_in_project'>,
) {
  return request.put<ApiResponse<ProjectMember>>(
    `/projects/${projectId}/members/${memberId}`,
    payload,
  )
}

export function deleteProjectMemberApi(projectId: string, memberId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/members/${memberId}`)
}

export function listEnvironmentsApi(projectId: string) {
  return request.get<ApiResponse<Environment[]>>(`/projects/${projectId}/environments`)
}

export function createEnvironmentApi(projectId: string, payload: EnvironmentPayload) {
  return request.post<ApiResponse<Environment>>(`/projects/${projectId}/environments`, payload)
}

export function updateEnvironmentApi(
  projectId: string,
  environmentId: string,
  payload: EnvironmentPayload,
) {
  return request.put<ApiResponse<Environment>>(
    `/projects/${projectId}/environments/${environmentId}`,
    payload,
  )
}

export function updateEnvironmentStatusApi(
  projectId: string,
  environmentId: string,
  status: EnvironmentStatus,
) {
  return request.patch<ApiResponse<Environment>>(
    `/projects/${projectId}/environments/${environmentId}/status`,
    { status },
  )
}

export function deleteEnvironmentApi(projectId: string, environmentId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/environments/${environmentId}`)
}

export function listEnvironmentVariablesApi(projectId: string, environmentId: string) {
  return request.get<ApiResponse<EnvironmentVariable[]>>(
    `/projects/${projectId}/environments/${environmentId}/variables`,
  )
}

export function createEnvironmentVariableApi(
  projectId: string,
  environmentId: string,
  payload: EnvironmentVariablePayload,
) {
  return request.post<ApiResponse<EnvironmentVariable>>(
    `/projects/${projectId}/environments/${environmentId}/variables`,
    payload,
  )
}

export function updateEnvironmentVariableApi(
  projectId: string,
  environmentId: string,
  variableId: string,
  payload: EnvironmentVariablePayload,
) {
  return request.put<ApiResponse<EnvironmentVariable>>(
    `/projects/${projectId}/environments/${environmentId}/variables/${variableId}`,
    payload,
  )
}

export function deleteEnvironmentVariableApi(
  projectId: string,
  environmentId: string,
  variableId: string,
) {
  return request.delete<ApiResponse<null>>(
    `/projects/${projectId}/environments/${environmentId}/variables/${variableId}`,
  )
}

export function listTestCasesApi(projectId: string, params: TestCaseListParams) {
  return request.get<ApiResponse<PageResult<TestCase>>>(`/projects/${projectId}/cases`, {
    params: {
      page: params.page,
      page_size: params.page_size,
      ...(params.keyword ? { keyword: params.keyword } : {}),
      ...(params.module_id ? { module_id: params.module_id } : {}),
      ...(params.case_type ? { case_type: params.case_type } : {}),
      ...(params.priority ? { priority: params.priority } : {}),
      ...(params.status ? { status: params.status } : {}),
    },
  })
}

export function createTestCaseApi(projectId: string, payload: TestCasePayload) {
  return request.post<ApiResponse<TestCase>>(`/projects/${projectId}/cases`, payload)
}

export function getTestCaseApi(projectId: string, caseId: string) {
  return request.get<ApiResponse<TestCase>>(`/projects/${projectId}/cases/${caseId}`)
}

export function updateTestCaseApi(projectId: string, caseId: string, payload: TestCasePayload) {
  return request.put<ApiResponse<TestCase>>(`/projects/${projectId}/cases/${caseId}`, payload)
}

export function updateTestCaseStatusApi(projectId: string, caseId: string, status: CaseStatus) {
  return request.patch<ApiResponse<TestCase>>(`/projects/${projectId}/cases/${caseId}/status`, {
    status,
  })
}

export function deleteTestCaseApi(projectId: string, caseId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/cases/${caseId}`)
}

export function listTestCaseStepsApi(projectId: string, caseId: string) {
  return request.get<ApiResponse<TestCaseStep[]>>(`/projects/${projectId}/cases/${caseId}/steps`)
}

export function createTestCaseStepApi(
  projectId: string,
  caseId: string,
  payload: TestCaseStepPayload,
) {
  return request.post<ApiResponse<TestCaseStep>>(
    `/projects/${projectId}/cases/${caseId}/steps`,
    payload,
  )
}

export function updateTestCaseStepApi(
  projectId: string,
  caseId: string,
  stepId: string,
  payload: TestCaseStepPayload,
) {
  return request.put<ApiResponse<TestCaseStep>>(
    `/projects/${projectId}/cases/${caseId}/steps/${stepId}`,
    payload,
  )
}

export function deleteTestCaseStepApi(projectId: string, caseId: string, stepId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/cases/${caseId}/steps/${stepId}`)
}

export function listTestSuitesApi(projectId: string, params: TestSuiteListParams) {
  return request.get<ApiResponse<PageResult<TestSuite>>>(`/projects/${projectId}/suites`, {
    params: {
      page: params.page,
      page_size: params.page_size,
      ...(params.keyword ? { keyword: params.keyword } : {}),
      ...(params.suite_type ? { suite_type: params.suite_type as SuiteType } : {}),
      ...(params.priority ? { priority: params.priority as SuitePriority } : {}),
      ...(params.status ? { status: params.status as SuiteStatus } : {}),
    },
  })
}

export function createTestSuiteApi(projectId: string, payload: TestSuitePayload) {
  return request.post<ApiResponse<TestSuite>>(`/projects/${projectId}/suites`, payload)
}

export function getTestSuiteApi(projectId: string, suiteId: string) {
  return request.get<ApiResponse<TestSuite>>(`/projects/${projectId}/suites/${suiteId}`)
}

export function updateTestSuiteApi(projectId: string, suiteId: string, payload: TestSuitePayload) {
  return request.put<ApiResponse<TestSuite>>(`/projects/${projectId}/suites/${suiteId}`, payload)
}

export function updateTestSuiteStatusApi(projectId: string, suiteId: string, status: SuiteStatus) {
  return request.patch<ApiResponse<TestSuite>>(`/projects/${projectId}/suites/${suiteId}/status`, {
    status,
  })
}

export function deleteTestSuiteApi(projectId: string, suiteId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/suites/${suiteId}`)
}

export function listTestSuiteCasesApi(projectId: string, suiteId: string) {
  return request.get<ApiResponse<TestSuiteCase[]>>(`/projects/${projectId}/suites/${suiteId}/cases`)
}

export function createTestSuiteCaseApi(
  projectId: string,
  suiteId: string,
  payload: TestSuiteCasePayload,
) {
  return request.post<ApiResponse<TestSuiteCase>>(
    `/projects/${projectId}/suites/${suiteId}/cases`,
    payload,
  )
}

export function updateTestSuiteCaseApi(
  projectId: string,
  suiteId: string,
  suiteCaseId: string,
  payload: TestSuiteCaseUpdatePayload,
) {
  return request.put<ApiResponse<TestSuiteCase>>(
    `/projects/${projectId}/suites/${suiteId}/cases/${suiteCaseId}`,
    payload,
  )
}

export function deleteTestSuiteCaseApi(projectId: string, suiteId: string, suiteCaseId: string) {
  return request.delete<ApiResponse<null>>(
    `/projects/${projectId}/suites/${suiteId}/cases/${suiteCaseId}`,
  )
}

export function listTestRunsApi(projectId: string, params: TestRunListParams) {
  return request.get<ApiResponse<PageResult<TestRun>>>(`/projects/${projectId}/runs`, {
    params: {
      page: params.page,
      page_size: params.page_size,
      ...(params.suite_id ? { suite_id: params.suite_id } : {}),
      ...(params.environment_id ? { environment_id: params.environment_id } : {}),
      ...(params.status ? { status: params.status } : {}),
      ...(params.trigger_type ? { trigger_type: params.trigger_type } : {}),
      ...(params.keyword ? { keyword: params.keyword } : {}),
    },
  })
}

export function createTestRunApi(projectId: string, payload: TestRunCreatePayload) {
  return request.post<ApiResponse<TestRunDetail>>(`/projects/${projectId}/runs`, payload)
}

export function getTestRunApi(projectId: string, runId: string) {
  return request.get<ApiResponse<TestRunDetail>>(`/projects/${projectId}/runs/${runId}`)
}

export function cancelTestRunApi(projectId: string, runId: string) {
  return request.patch<ApiResponse<TestRunDetail>>(`/projects/${projectId}/runs/${runId}/cancel`)
}

export function retryTestRunApi(projectId: string, runId: string) {
  return request.post<ApiResponse<TestRunDetail>>(`/projects/${projectId}/runs/${runId}/retry`)
}

export function listTestRunCasesApi(projectId: string, runId: string) {
  return request.get<ApiResponse<TestRunCase[]>>(`/projects/${projectId}/runs/${runId}/cases`)
}

export function listTestRunLogsApi(
  projectId: string,
  runId: string,
  afterId?: string,
  afterCreatedAt?: string,
) {
  return request.get<ApiResponse<TestRunLog[]>>(`/projects/${projectId}/runs/${runId}/logs`, {
    params: {
      limit: 200,
      ...(afterId ? { after_id: afterId } : {}),
      ...(afterCreatedAt ? { after_created_at: afterCreatedAt } : {}),
    },
  })
}

export function listTestRunStepsApi(projectId: string, runId: string, runCaseId: string) {
  return request.get<ApiResponse<TestRunStep[]>>(
    `/projects/${projectId}/runs/${runId}/cases/${runCaseId}/steps`,
  )
}

export function listMockEndpointsApi(projectId: string, params: MockEndpointListParams) {
  return request.get<ApiResponse<PageResult<MockEndpoint>>>(`/projects/${projectId}/mocks`, {
    params: {
      page: params.page,
      page_size: params.page_size,
      ...(params.keyword ? { keyword: params.keyword } : {}),
      ...(params.environment_id ? { environment_id: params.environment_id } : {}),
      ...(params.method ? { method: params.method as MockMethod } : {}),
      ...(params.status ? { status: params.status as MockEndpointStatus } : {}),
    },
  })
}

export function createMockEndpointApi(projectId: string, payload: MockEndpointPayload) {
  return request.post<ApiResponse<MockEndpoint>>(`/projects/${projectId}/mocks`, payload)
}

export function updateMockEndpointApi(
  projectId: string,
  endpointId: string,
  payload: MockEndpointPayload,
) {
  return request.put<ApiResponse<MockEndpoint>>(
    `/projects/${projectId}/mocks/${endpointId}`,
    payload,
  )
}

export function updateMockEndpointStatusApi(
  projectId: string,
  endpointId: string,
  status: MockEndpointStatus,
) {
  return request.patch<ApiResponse<MockEndpoint>>(
    `/projects/${projectId}/mocks/${endpointId}/status`,
    { status },
  )
}

export function deleteMockEndpointApi(projectId: string, endpointId: string) {
  return request.delete<ApiResponse<null>>(`/projects/${projectId}/mocks/${endpointId}`)
}

export function listMockRulesApi(projectId: string, endpointId: string) {
  return request.get<ApiResponse<MockRule[]>>(`/projects/${projectId}/mocks/${endpointId}/rules`)
}

export function createMockRuleApi(projectId: string, endpointId: string, payload: MockRulePayload) {
  return request.post<ApiResponse<MockRule>>(
    `/projects/${projectId}/mocks/${endpointId}/rules`,
    payload,
  )
}

export function updateMockRuleApi(
  projectId: string,
  endpointId: string,
  ruleId: string,
  payload: MockRulePayload,
) {
  return request.put<ApiResponse<MockRule>>(
    `/projects/${projectId}/mocks/${endpointId}/rules/${ruleId}`,
    payload,
  )
}

export function deleteMockRuleApi(projectId: string, endpointId: string, ruleId: string) {
  return request.delete<ApiResponse<null>>(
    `/projects/${projectId}/mocks/${endpointId}/rules/${ruleId}`,
  )
}
