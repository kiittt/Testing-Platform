# Day 30 演示脚本

## 准备

1. 启动后端和前端，或按 `DEPLOYMENT.md` 使用 Docker Compose 启动。
2. 使用默认账号登录：
   - 用户名：`admin`
   - 密码：`admin123`

## 演示流程

### 1. 登录

- 打开登录页。
- 输入默认账号。
- 登录后进入工作台。

验收点：

- 未登录访问业务页会跳转登录页。
- 登录后顶部显示当前用户。

### 2. 创建项目

- 进入“项目管理”。
- 新建项目：
  - 名称：`MVP 演示项目`
  - 编码：`mvp-demo`
  - 描述：`Day 30 验收演示项目`
- 进入项目详情。

验收点：

- 项目列表显示新项目。
- 刷新后项目仍存在。

### 3. 创建模块

- 在项目详情页打开“模块”。
- 新建模块：
  - 名称：`认证模块`
  - 编码：`auth`
  - 排序：`1`

验收点：

- 模块列表展示新模块。

### 4. 创建环境

- 进入“环境管理”。
- 选择 `MVP 演示项目`。
- 新建环境：
  - 名称：`演示环境`
  - 编码：`demo`
  - Base URL：`https://api.demo.test`
  - 状态：`启用`
- 添加环境变量：
  - Key：`TOKEN`
  - Value：`demo-token`
  - 敏感：开启

验收点：

- 环境列表显示新环境。
- 敏感变量保存后返回脱敏值。

### 5. 创建用例和步骤

- 进入“用例库”。
- 选择 `MVP 演示项目`。
- 新建 API 用例：
  - 名称：`登录并查询用户`
  - 模块：`认证模块`
  - 类型：`API`
  - 优先级：`P0`
  - 状态：`启用`
  - 标签：`smoke`、`mvp`
- 进入用例详情。
- 新增步骤 1：
  - 名称：`登录`
  - 方法：`POST`
  - URL：`/login`
  - Config：

```json
{
  "method": "POST",
  "url": "/login",
  "headers": {
    "Authorization": "Bearer {{TOKEN}}"
  },
  "body": {
    "username": "admin"
  }
}
```

- Assertion：

```json
{
  "status_code": 200,
  "jsonpath": {
    "$.code": 0
  },
  "extract": {
    "access_token": "$.data.access_token"
  }
}
```

- 新增步骤 2：
  - 名称：`查询用户`
  - 方法：`GET`
  - URL：`/profile`
  - Config：

```json
{
  "method": "GET",
  "url": "/profile",
  "headers": {
    "Authorization": "Bearer {{access_token}}"
  }
}
```

- Assertion：

```json
{
  "status_code": 200,
  "jsonpath": {
    "$.data.username": "admin"
  }
}
```

验收点：

- 用例详情展示两个 API 步骤。
- JSON 配置保存前有格式校验。

### 6. 创建测试套件

- 进入“测试套件”。
- 选择 `MVP 演示项目`。
- 新建套件：
  - 名称：`MVP 冒烟套件`
  - 类型：`冒烟`
  - 优先级：`P0`
  - 状态：`启用`
- 添加用例 `登录并查询用户`。

验收点：

- 套件详情展示已绑定用例。
- 可调整用例排序和启用状态。

### 7. 执行套件

- 进入“执行中心”。
- 选择项目、套件和环境。
- 点击“执行套件”。

验收点：

- 生成执行编号。
- 执行任务进入 `pending/running/passed/failed/canceled` 状态之一。
- 日志面板持续刷新。

### 8. 查看报告

- 进入“测试报告”。
- 选择项目。
- 查看最近执行。
- 打开报告详情。
- 查看用例结果和步骤快照。
- 导出 CSV。

验收点：

- 报告统计使用真实执行数据。
- 报告详情展示用例结果、日志、步骤请求/响应快照。
- CSV 可下载。

## 演示说明

如果没有真实被测 API，可使用后端测试里的 `httpx.MockTransport` 主链路测试证明执行引擎能力；正式演示建议准备一个可访问的演示 API 服务，以便从前端触发真实通过结果。
