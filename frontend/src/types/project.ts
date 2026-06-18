export type ProjectStatus = 'active' | 'archived' | 'disabled'

export interface Project {
  id: string
  name: string
  code: string
  description: string | null
  owner_id: string | null
  status: ProjectStatus
  created_at: string
  updated_at: string
}

export interface ProjectFormPayload {
  name: string
  code: string
  description?: string | null
  owner_id?: string | null
  status: ProjectStatus
}

export interface ProjectListParams {
  keyword?: string
  status?: ProjectStatus | ''
  page: number
  page_size: number
}

export interface ProjectModule {
  id: string
  project_id: string
  name: string
  code: string
  parent_id: string | null
  sort_order: number
  created_at: string
  updated_at: string
}

export interface ProjectModulePayload {
  name: string
  code: string
  parent_id?: string | null
  sort_order: number
}

export interface ProjectMember {
  id: string
  project_id: string
  user_id: string
  username: string
  display_name: string
  email: string
  role_in_project: string
  created_at: string
  updated_at: string
}

export interface ProjectMemberPayload {
  user_id?: string | null
  username?: string | null
  display_name?: string | null
  email?: string | null
  role_in_project: string
}

export type EnvironmentStatus = 'active' | 'readonly' | 'disabled'

export interface Environment {
  id: string
  project_id: string
  name: string
  code: string
  base_url: string
  description: string | null
  status: EnvironmentStatus
  created_at: string
  updated_at: string
}

export interface EnvironmentPayload {
  name: string
  code: string
  base_url: string
  description?: string | null
  status: EnvironmentStatus
}

export interface EnvironmentVariable {
  id: string
  environment_id: string
  key: string
  value: string
  is_secret: boolean
  description: string | null
  created_at: string
  updated_at: string
}

export interface EnvironmentVariablePayload {
  key: string
  value?: string
  is_secret: boolean
  description?: string | null
}

export type CaseType = 'api' | 'ui' | 'mixed'
export type CasePriority = 'P0' | 'P1' | 'P2'
export type CaseStatus = 'draft' | 'active' | 'disabled'
export type StepType = 'api' | 'ui' | 'wait' | 'script'

export interface TestCase {
  id: string
  project_id: string
  module_id: string | null
  name: string
  case_type: CaseType
  priority: CasePriority
  status: CaseStatus
  owner_id: string | null
  tags: string[]
  description: string | null
  created_at: string
  updated_at: string
}

export interface TestCasePayload {
  name: string
  module_id?: string | null
  case_type: CaseType
  priority: CasePriority
  status: CaseStatus
  owner_id?: string | null
  tags: string[]
  description?: string | null
}

export interface TestCaseListParams {
  keyword?: string
  module_id?: string
  case_type?: CaseType | ''
  priority?: CasePriority | ''
  status?: CaseStatus | ''
  page: number
  page_size: number
}

export interface TestCaseStep {
  id: string
  case_id: string
  step_order: number
  step_type: StepType
  name: string
  config: Record<string, unknown>
  assertion: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface TestCaseStepPayload {
  step_order: number
  step_type: StepType
  name: string
  config: Record<string, unknown>
  assertion: Record<string, unknown>
}

export type SuiteType = 'smoke' | 'regression' | 'custom'
export type SuitePriority = 'P0' | 'P1' | 'P2'
export type SuiteStatus = 'active' | 'disabled'

export interface TestSuite {
  id: string
  project_id: string
  name: string
  suite_type: SuiteType
  priority: SuitePriority
  owner_id: string | null
  schedule_enabled: boolean
  cron_expr: string | null
  status: SuiteStatus
  created_at: string
  updated_at: string
}

export interface TestSuitePayload {
  name: string
  suite_type: SuiteType
  priority: SuitePriority
  owner_id?: string | null
  schedule_enabled: boolean
  cron_expr?: string | null
  status: SuiteStatus
}

export interface TestSuiteListParams {
  keyword?: string
  suite_type?: SuiteType | ''
  priority?: SuitePriority | ''
  status?: SuiteStatus | ''
  page: number
  page_size: number
}

export interface TestSuiteCase {
  id: string
  suite_id: string
  case_id: string
  run_order: number
  enabled: boolean
  created_at: string
  updated_at: string
  case: TestCase | null
}

export interface TestSuiteCasePayload {
  case_id: string
  run_order: number
  enabled: boolean
}

export interface TestSuiteCaseUpdatePayload {
  run_order?: number
  enabled?: boolean
}

export type RunTriggerType = 'manual' | 'schedule' | 'ci'
export type RunStatus = 'pending' | 'running' | 'passed' | 'failed' | 'canceled'
export type RunCaseStatus = 'pending' | 'running' | 'passed' | 'failed' | 'skipped'
export type RunStepStatus = 'passed' | 'failed' | 'skipped'
export type RunLogLevel = 'info' | 'warning' | 'error'

export interface TestRun {
  id: string
  run_no: string
  project_id: string
  suite_id: string
  environment_id: string
  trigger_type: RunTriggerType
  status: RunStatus
  total_count: number
  passed_count: number
  failed_count: number
  skipped_count: number
  duration_ms: number
  started_at: string | null
  finished_at: string | null
  created_by: string | null
  created_at: string
}

export interface TestRunCase {
  id: string
  run_id: string
  case_id: string
  case_name: string
  status: RunCaseStatus
  error_message: string | null
  duration_ms: number
  started_at: string | null
  finished_at: string | null
}

export interface TestRunDetail extends TestRun {
  cases: TestRunCase[]
}

export interface TestRunCreatePayload {
  suite_id: string
  environment_id: string
  trigger_type: RunTriggerType
}

export interface TestRunListParams {
  suite_id?: string
  environment_id?: string
  status?: RunStatus | ''
  trigger_type?: RunTriggerType | ''
  keyword?: string
  page: number
  page_size: number
}

export interface TestRunLog {
  id: string
  run_id: string
  level: RunLogLevel
  message: string
  context: Record<string, unknown>
  created_at: string
}

export interface TestRunStep {
  id: string
  run_case_id: string
  step_id: string
  step_name: string
  status: RunStepStatus
  request_snapshot: Record<string, unknown>
  response_snapshot: Record<string, unknown>
  error_message: string | null
  duration_ms: number
  created_at: string
}

export type MockMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
export type MockEndpointStatus = 'active' | 'disabled'
export type MockRuleMatchType = 'exact' | 'contains' | 'regex' | 'json_path'

export interface MockEndpoint {
  id: string
  project_id: string
  environment_id: string
  name: string
  method: MockMethod
  path: string
  status: MockEndpointStatus
  created_by: string | null
  created_at: string
  updated_at: string
}

export interface MockEndpointPayload {
  environment_id: string
  name: string
  method: MockMethod
  path: string
  status: MockEndpointStatus
  created_by?: string | null
}

export interface MockEndpointListParams {
  keyword?: string
  environment_id?: string
  method?: MockMethod | ''
  status?: MockEndpointStatus | ''
  page: number
  page_size: number
}

export interface MockRule {
  id: string
  endpoint_id: string
  name: string
  priority: number
  match_type: MockRuleMatchType
  match_config: Record<string, unknown>
  response_status: number
  response_headers: Record<string, unknown>
  response_body: unknown
  delay_ms: number
  enabled: boolean
  created_at: string
  updated_at: string
}

export interface MockRulePayload {
  name: string
  priority: number
  match_type: MockRuleMatchType
  match_config: Record<string, unknown>
  response_status: number
  response_headers: Record<string, unknown>
  response_body: unknown
  delay_ms: number
  enabled: boolean
}
