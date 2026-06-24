# 发帖后回到首页 API 用例链路

来源：`api.md`

## 业务目标

覆盖“用户发布帖子后回到首页，并能在首页/详情接口看到新帖子”的 API 主链路。

## 纳入核心链路的接口

| 顺序 | 接口 | 目的 |
|---|---|---|
| 1 | `POST /api/v1/source/small/upload-pre` | 获取图片上传预签名 |
| 2 | `POST /api/v1/post/post/img-transfer-title` | 根据封面图生成标题 |
| 3 | `POST /api/v1/post/post/create` | 创建帖子 |
| 4 | `GET /api/v1/post/post/tag/post` | 回到首页查询帖子流 |
| 5 | `GET /api/v1/post/post/detail` | 查询帖子详情 |

## 排除的请求

- Chrome extension 本地配置请求
- Google Analytics / Facebook Pixel / SDK collector 等埋点请求
- 与业务断言无关的营销活动请求

这些请求不影响“发帖后回到首页”核心业务结果，建议不纳入 P0 主链路用例。

## 平台覆盖方式

该场景已通过新增后端集成测试覆盖：

```bash
cd backend
./.venv/bin/python -m pytest tests/test_publish_post_flow.py -q
```

测试会使用平台真实接口完成：

- 登录
- 创建项目
- 创建模块
- 创建环境
- 创建环境变量
- 创建 API 用例
- 创建 5 个 API 步骤
- 创建测试套件
- 套件绑定用例
- 创建执行任务
- 执行引擎运行步骤
- 变量替换与提取
- JSONPath 断言
- 查询日志
- 查询报告详情
- 查询步骤快照

## 变量设计

| 变量 | 来源 | 用途 |
|---|---|---|
| `SEAME_TOKEN` | 环境变量 | Cookie 鉴权 |
| `DEVICE_ID` | 环境变量 | `seame-device-id` header |
| `SITE_ID` | 环境变量 | `x-site` header |
| `COVER_URL` | 环境变量 | 发帖图片 URL |
| `generated_title` | 步骤 2 提取 | 创建帖子标题 |
| `post_id` | 步骤 3 提取 | 首页和详情查询 |

## 断言点

- 上传预签名返回 `code = 0` 和 `upload_id`
- 图片生成标题返回 `code = 0` 并提取标题
- 创建帖子返回 `code = 0` 并提取 `post_id`
- 首页帖子流首条返回新发帖 ID 和标题
- 帖子详情返回新发帖 ID 和正文
- 执行日志包含创建、开始、用例开始、用例通过、执行完成
- 步骤快照包含变量替换后的请求体、query 和响应 body

## 敏感信息处理

`api.md` 中包含 Cookie、Token、设备 ID 等真实会话信息。本用例不固化这些值，统一使用环境变量占位，并在测试里使用 MockTransport 模拟被测 API 响应。
