# 自动化测试平台数据库设计

## 1. 设计目标

本数据库设计面向自动化测试工具平台，支持以下核心能力：

- 项目、模块、成员管理
- 用例库管理
- 测试套件编排
- 执行中心与任务调度
- Mock 接口管理
- 环境变量管理
- 测试报告与执行日志
- 用户、角色、权限管理

推荐数据库：

- 主库：PostgreSQL
- 缓存/任务状态：Redis
- 文件存储：本地文件、MinIO 或对象存储

## 2. 命名规范

- 表名使用小写蛇形命名，例如 `test_case`
- 主键统一使用 `id`
- 时间字段统一使用：
  - `created_at`
  - `updated_at`
  - `deleted_at`
- 逻辑删除使用 `deleted_at IS NULL`
- 状态字段使用字符串枚举，便于前端展示
- JSON 配置字段使用 PostgreSQL `JSONB`

## 3. 核心实体关系

```mermaid
erDiagram
    user_account ||--o{ project_member : joins
    project ||--o{ project_module : has
    project ||--o{ test_suite : has
    project ||--o{ test_case : has
    project_module ||--o{ test_case : contains
    test_suite ||--o{ test_suite_case : includes
    test_case ||--o{ test_suite_case : belongs
    test_suite ||--o{ test_run : runs
    test_run ||--o{ test_run_case : contains
    test_run ||--o{ test_run_log : writes
    project ||--o{ mock_endpoint : has
    project ||--o{ environment : has
    role ||--o{ user_role : assigned
    user_account ||--o{ user_role : owns
```

## 4. 用户与权限

### 4.1 user_account

用户表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| username | VARCHAR(64) | 用户名 |
| display_name | VARCHAR(64) | 展示名 |
| email | VARCHAR(128) | 邮箱 |
| password_hash | VARCHAR(255) | 密码哈希 |
| status | VARCHAR(32) | active / disabled |
| last_login_at | TIMESTAMP | 最近登录时间 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

建议索引：

- `idx_user_username`
- `idx_user_email`

### 4.2 role

角色表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| name | VARCHAR(64) | 角色名 |
| code | VARCHAR(64) | 角色编码 |
| description | TEXT | 描述 |
| status | VARCHAR(32) | active / disabled |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 4.3 permission

权限表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| name | VARCHAR(64) | 权限名 |
| code | VARCHAR(128) | 权限编码，例如 `case:create` |
| module | VARCHAR(64) | 所属模块 |
| description | TEXT | 描述 |

### 4.4 user_role

用户角色关联表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| user_id | UUID | 用户 ID |
| role_id | UUID | 角色 ID |
| created_at | TIMESTAMP | 创建时间 |

### 4.5 role_permission

角色权限关联表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| role_id | UUID | 角色 ID |
| permission_id | UUID | 权限 ID |
| created_at | TIMESTAMP | 创建时间 |

## 5. 项目管理

### 5.1 project

项目表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| name | VARCHAR(128) | 项目名称 |
| code | VARCHAR(64) | 项目编码 |
| description | TEXT | 项目描述 |
| owner_id | UUID | 负责人 |
| status | VARCHAR(32) | active / archived / disabled |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

建议索引：

- `idx_project_code`
- `idx_project_owner_id`

### 5.2 project_member

项目成员表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| user_id | UUID | 用户 ID |
| role_in_project | VARCHAR(64) | 项目内角色 |
| created_at | TIMESTAMP | 创建时间 |

### 5.3 project_module

项目模块表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| name | VARCHAR(128) | 模块名称 |
| code | VARCHAR(64) | 模块编码 |
| parent_id | UUID | 父模块 ID |
| sort_order | INT | 排序 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

## 6. 环境管理

### 6.1 environment

环境表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| name | VARCHAR(64) | Dev / Test / Prod |
| code | VARCHAR(64) | 环境编码 |
| base_url | VARCHAR(255) | 基础域名 |
| description | TEXT | 描述 |
| status | VARCHAR(32) | active / readonly / disabled |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 6.2 environment_variable

环境变量表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| environment_id | UUID | 环境 ID |
| key | VARCHAR(128) | 变量名 |
| value | TEXT | 变量值 |
| is_secret | BOOLEAN | 是否敏感 |
| description | TEXT | 描述 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

## 7. 用例库

### 7.1 test_case

测试用例表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| module_id | UUID | 模块 ID |
| name | VARCHAR(255) | 用例名称 |
| case_type | VARCHAR(32) | api / ui / mixed |
| priority | VARCHAR(16) | P0 / P1 / P2 |
| status | VARCHAR(32) | draft / active / disabled |
| owner_id | UUID | 负责人 |
| tags | JSONB | 标签数组 |
| description | TEXT | 描述 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

建议索引：

- `idx_case_project_id`
- `idx_case_module_id`
- `idx_case_priority`
- `idx_case_status`

### 7.2 test_case_step

用例步骤表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| case_id | UUID | 用例 ID |
| step_order | INT | 步骤顺序 |
| step_type | VARCHAR(32) | api / ui / wait / script |
| name | VARCHAR(255) | 步骤名称 |
| config | JSONB | 步骤配置 |
| assertion | JSONB | 断言配置 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

API 步骤 `config` 示例：

```json
{
  "method": "POST",
  "url": "/api/auth/login",
  "headers": {
    "Content-Type": "application/json"
  },
  "body": {
    "phone": "{{phone}}",
    "code": "{{code}}"
  }
}
```

UI 步骤 `config` 示例：

```json
{
  "action": "click",
  "selector": "[data-testid='login-button']",
  "timeout": 5000
}
```

### 7.3 test_case_variable

用例变量表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| case_id | UUID | 用例 ID |
| key | VARCHAR(128) | 变量名 |
| value | TEXT | 默认值 |
| source | VARCHAR(32) | static / env / extract |
| created_at | TIMESTAMP | 创建时间 |

## 8. 测试套件

### 8.1 test_suite

测试套件表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| name | VARCHAR(255) | 套件名称 |
| suite_type | VARCHAR(32) | smoke / regression / custom |
| priority | VARCHAR(16) | P0 / P1 / P2 |
| owner_id | UUID | 负责人 |
| schedule_enabled | BOOLEAN | 是否开启定时 |
| cron_expr | VARCHAR(64) | Cron 表达式 |
| status | VARCHAR(32) | active / disabled |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

### 8.2 test_suite_case

套件用例关联表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| suite_id | UUID | 套件 ID |
| case_id | UUID | 用例 ID |
| run_order | INT | 执行顺序 |
| enabled | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |

## 9. 执行中心

### 9.1 test_run

测试执行任务表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| run_no | VARCHAR(64) | 执行编号 |
| project_id | UUID | 项目 ID |
| suite_id | UUID | 套件 ID |
| environment_id | UUID | 环境 ID |
| trigger_type | VARCHAR(32) | manual / schedule / ci |
| status | VARCHAR(32) | pending / running / passed / failed / canceled |
| total_count | INT | 用例总数 |
| passed_count | INT | 通过数 |
| failed_count | INT | 失败数 |
| skipped_count | INT | 跳过数 |
| duration_ms | INT | 总耗时 |
| started_at | TIMESTAMP | 开始时间 |
| finished_at | TIMESTAMP | 结束时间 |
| created_by | UUID | 创建人 |
| created_at | TIMESTAMP | 创建时间 |

建议索引：

- `idx_run_project_id`
- `idx_run_suite_id`
- `idx_run_status`
- `idx_run_created_at`

### 9.2 test_run_case

执行用例结果表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| run_id | UUID | 执行任务 ID |
| case_id | UUID | 用例 ID |
| case_name | VARCHAR(255) | 用例快照名称 |
| status | VARCHAR(32) | pending / running / passed / failed / skipped |
| error_message | TEXT | 错误信息 |
| duration_ms | INT | 耗时 |
| started_at | TIMESTAMP | 开始时间 |
| finished_at | TIMESTAMP | 结束时间 |

### 9.3 test_run_step

执行步骤结果表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| run_case_id | UUID | 执行用例 ID |
| step_id | UUID | 原始步骤 ID |
| step_name | VARCHAR(255) | 步骤名称 |
| status | VARCHAR(32) | passed / failed / skipped |
| request_snapshot | JSONB | 请求快照 |
| response_snapshot | JSONB | 响应快照 |
| error_message | TEXT | 错误信息 |
| duration_ms | INT | 耗时 |
| created_at | TIMESTAMP | 创建时间 |

### 9.4 test_run_log

执行日志表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| run_id | UUID | 执行任务 ID |
| level | VARCHAR(16) | info / warning / error |
| message | TEXT | 日志内容 |
| context | JSONB | 上下文 |
| created_at | TIMESTAMP | 创建时间 |

### 9.5 test_artifact

测试附件表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| run_id | UUID | 执行任务 ID |
| run_case_id | UUID | 执行用例 ID |
| artifact_type | VARCHAR(32) | screenshot / video / report / log |
| file_name | VARCHAR(255) | 文件名 |
| file_url | VARCHAR(512) | 文件地址 |
| file_size | BIGINT | 文件大小 |
| created_at | TIMESTAMP | 创建时间 |

## 10. Mock 管理

### 10.1 mock_endpoint

Mock 接口表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| environment_id | UUID | 环境 ID |
| name | VARCHAR(255) | Mock 名称 |
| method | VARCHAR(16) | GET / POST / PUT / PATCH / DELETE |
| path | VARCHAR(255) | 接口路径 |
| status | VARCHAR(32) | active / disabled |
| created_by | UUID | 创建人 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| deleted_at | TIMESTAMP | 删除时间 |

### 10.2 mock_rule

Mock 规则表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| endpoint_id | UUID | Mock 接口 ID |
| name | VARCHAR(255) | 规则名称 |
| priority | INT | 优先级 |
| match_type | VARCHAR(32) | exact / contains / regex / json_path |
| match_config | JSONB | 匹配配置 |
| response_status | INT | 响应状态码 |
| response_headers | JSONB | 响应头 |
| response_body | JSONB | 响应体 |
| delay_ms | INT | 延迟 |
| enabled | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

匹配配置示例：

```json
{
  "query": {
    "type": "vip"
  },
  "body": {
    "$.userId": "10001"
  }
}
```

## 11. 测试数据

### 11.1 dataset

测试数据集表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| name | VARCHAR(255) | 数据集名称 |
| description | TEXT | 描述 |
| created_by | UUID | 创建人 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 11.2 dataset_row

测试数据行表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| dataset_id | UUID | 数据集 ID |
| row_index | INT | 行号 |
| data | JSONB | 数据内容 |
| enabled | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |

## 12. 缺陷管理

### 12.1 defect

缺陷表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| run_case_id | UUID | 执行用例 ID |
| title | VARCHAR(255) | 缺陷标题 |
| severity | VARCHAR(16) | blocker / critical / major / minor |
| status | VARCHAR(32) | open / fixed / closed / ignored |
| assignee_id | UUID | 处理人 |
| external_url | VARCHAR(512) | 外部缺陷链接 |
| description | TEXT | 描述 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

## 13. 审计日志

### 13.1 audit_log

操作审计表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| user_id | UUID | 操作人 |
| action | VARCHAR(128) | 操作类型 |
| resource_type | VARCHAR(64) | 资源类型 |
| resource_id | UUID | 资源 ID |
| before_data | JSONB | 操作前数据 |
| after_data | JSONB | 操作后数据 |
| ip_address | VARCHAR(64) | IP |
| user_agent | TEXT | User-Agent |
| created_at | TIMESTAMP | 创建时间 |

## 14. 通知与集成

### 14.1 integration_config

第三方集成配置表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| integration_type | VARCHAR(32) | jira / tapd / webhook / dingtalk / wecom |
| name | VARCHAR(128) | 名称 |
| config | JSONB | 配置 |
| enabled | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 14.2 notification_rule

通知规则表。

| 字段 | 类型 | 说明 |
|---|---|---|
| id | UUID | 主键 |
| project_id | UUID | 项目 ID |
| name | VARCHAR(128) | 规则名称 |
| event_type | VARCHAR(64) | run_failed / run_finished / defect_created |
| channel | VARCHAR(32) | email / dingtalk / wecom / webhook |
| target_config | JSONB | 目标配置 |
| enabled | BOOLEAN | 是否启用 |
| created_at | TIMESTAMP | 创建时间 |

## 15. 推荐枚举

### 用例类型

| 值 | 说明 |
|---|---|
| api | 接口自动化 |
| ui | UI 自动化 |
| mixed | 混合用例 |

### 执行状态

| 值 | 说明 |
|---|---|
| pending | 等待中 |
| running | 运行中 |
| passed | 通过 |
| failed | 失败 |
| skipped | 跳过 |
| canceled | 已取消 |

### 触发方式

| 值 | 说明 |
|---|---|
| manual | 手动执行 |
| schedule | 定时执行 |
| ci | CI/CD 触发 |

## 16. MVP 建议优先实现表

第一版建议先实现以下表：

1. `user_account`
2. `role`
3. `permission`
4. `user_role`
5. `role_permission`
6. `project`
7. `project_module`
8. `project_member`
9. `environment`
10. `environment_variable`
11. `test_case`
12. `test_case_step`
13. `test_suite`
14. `test_suite_case`
15. `test_run`
16. `test_run_case`
17. `test_run_log`
18. `mock_endpoint`
19. `mock_rule`
20. `audit_log`

后续再扩展：

- `dataset`
- `dataset_row`
- `test_run_step`
- `test_artifact`
- `defect`
- `integration_config`
- `notification_rule`

## 17. SQLAlchemy 模型建议

建议每张表都继承统一基础字段：

```python
class TimestampMixin:
    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]
    deleted_at: Mapped[datetime | None]
```

主键建议：

```python
id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
```

JSON 字段建议：

```python
config: Mapped[dict] = mapped_column(JSONB, default=dict)
```

## 18. Redis Key 设计

执行任务状态：

```text
test_run:{run_id}:status
```

实时日志：

```text
test_run:{run_id}:logs
```

任务锁：

```text
test_suite:{suite_id}:lock
```

执行进度：

```text
test_run:{run_id}:progress
```

## 19. 后续扩展建议

- 如果执行日志量很大，`test_run_log` 可以按月份分区
- 大文件不要直接存数据库，存对象存储，只保留 URL
- `test_case_step.config` 和 `assertion` 使用 JSONB，便于兼容 API、UI、脚本步骤
- 高频查询字段必须加索引，尤其是 `project_id`、`suite_id`、`run_id`、`status`
- Mock 匹配规则建议单独拆表，方便一个接口配置多个场景
- 审计日志建议只追加，不更新，不删除
