const menuItems = [
  { id: "dashboard", label: "工作台", icon: "▥" },
  { id: "projects", label: "项目管理", icon: "▦" },
  { id: "cases", label: "用例库", icon: "☑" },
  { id: "suites", label: "测试套件", icon: "▤" },
  { id: "execution", label: "执行中心", icon: "▶" },
  { id: "mock", label: "Mock 管理", icon: "⇄" },
  { id: "reports", label: "测试报告", icon: "◷" },
  { id: "environments", label: "环境管理", icon: "◎" },
  { id: "settings", label: "系统设置", icon: "⚙" }
];

let projects = [
  { id: "web", name: "Web 应用回归", owner: "QA-01", modules: 12, suites: 4, rate: 92, status: "活跃", description: "核心 Web 端回归项目" },
  { id: "trade", name: "交易链路", owner: "QA-03", modules: 8, suites: 3, rate: 100, status: "活跃", description: "下单、库存、支付主链路" },
  { id: "member", name: "会员中心", owner: "QA-02", modules: 9, suites: 5, rate: 84, status: "观察", description: "资料、安全和通知相关能力" }
];

let suites = [
  {
    id: "auth",
    project: "Web 应用回归",
    name: "登录与权限校验",
    owner: "QA-01",
    tag: "P0",
    modules: ["登录", "权限", "会话"],
    bugs: 1,
    type: "回归",
    schedule: "每天 09:30",
    cases: [
      {
        id: "TC-AUTH-001",
        title: "手机号验证码登录成功",
        api: "/api/auth/login",
        method: "POST",
        priority: "P0",
        duration: 428,
        status: "passed",
        assertion: "token 存在且角色权限与用户组一致"
      },
      {
        id: "TC-AUTH-002",
        title: "错误验证码被拦截",
        api: "/api/auth/login",
        method: "POST",
        priority: "P0",
        duration: 311,
        status: "passed",
        assertion: "返回 401，错误码 AUTH_CODE_INVALID"
      },
      {
        id: "TC-AUTH-003",
        title: "普通用户访问管理员接口",
        api: "/api/admin/users",
        method: "GET",
        priority: "P0",
        duration: 537,
        status: "failed",
        assertion: "期望 403，实际返回 200"
      },
      {
        id: "TC-AUTH-004",
        title: "刷新 token 后保持会话",
        api: "/api/auth/refresh",
        method: "POST",
        priority: "P1",
        duration: 266,
        status: "passed",
        assertion: "刷新成功且旧 token 失效"
      }
    ]
  },
  {
    id: "order",
    project: "交易链路",
    name: "订单创建与支付回调",
    owner: "QA-03",
    tag: "P0",
    modules: ["下单", "库存", "支付"],
    bugs: 0,
    type: "冒烟",
    schedule: "每次发版",
    cases: [
      {
        id: "TC-ORD-001",
        title: "创建实物商品订单",
        api: "/api/orders",
        method: "POST",
        priority: "P0",
        duration: 612,
        status: "passed",
        assertion: "订单号、金额、库存扣减均正确"
      },
      {
        id: "TC-ORD-002",
        title: "库存不足阻止下单",
        api: "/api/orders",
        method: "POST",
        priority: "P1",
        duration: 389,
        status: "passed",
        assertion: "返回 STOCK_NOT_ENOUGH"
      },
      {
        id: "TC-ORD-003",
        title: "支付回调幂等处理",
        api: "/api/payments/callback",
        method: "POST",
        priority: "P0",
        duration: 744,
        status: "passed",
        assertion: "重复回调不重复发货"
      }
    ]
  },
  {
    id: "profile",
    project: "会员中心",
    name: "资料维护与安全策略",
    owner: "QA-02",
    tag: "P1",
    modules: ["资料", "安全", "通知"],
    bugs: 2,
    type: "回归",
    schedule: "每周一 10:00",
    cases: [
      {
        id: "TC-PRO-001",
        title: "修改昵称后同步个人页",
        api: "/api/profile",
        method: "PATCH",
        priority: "P1",
        duration: 258,
        status: "passed",
        assertion: "资料页和导航用户信息同步更新"
      },
      {
        id: "TC-PRO-002",
        title: "绑定邮箱触发验证邮件",
        api: "/api/profile/email",
        method: "POST",
        priority: "P1",
        duration: 679,
        status: "failed",
        assertion: "期望 queued，实际 timeout"
      },
      {
        id: "TC-PRO-003",
        title: "敏感字段脱敏展示",
        api: "/api/profile/security",
        method: "GET",
        priority: "P0",
        duration: 330,
        status: "passed",
        assertion: "手机号与证件号符合脱敏规则"
      },
      {
        id: "TC-PRO-004",
        title: "关闭营销通知",
        api: "/api/profile/notice",
        method: "PATCH",
        priority: "P2",
        duration: 221,
        status: "passed",
        assertion: "偏好保存成功且消息中心不再推送"
      }
    ]
  }
];

let mockEndpoints = [
  {
    id: "mock-auth-login",
    api: "/api/auth/login",
    method: "POST",
    status: 200,
    scene: "登录成功",
    delay: 120,
    response: {
      code: 0,
      message: "ok",
      data: {
        token: "mock.jwt.token",
        expiresIn: 7200,
        user: { id: 1032, name: "测试账号", roles: ["member"] }
      }
    }
  },
  {
    id: "mock-admin-users",
    api: "/api/admin/users",
    method: "GET",
    status: 403,
    scene: "无权限",
    delay: 80,
    response: { code: "PERMISSION_DENIED", message: "当前账号无管理员权限", data: null }
  },
  {
    id: "mock-auth-refresh",
    api: "/api/auth/refresh",
    method: "POST",
    status: 200,
    scene: "刷新成功",
    delay: 90,
    response: { code: 0, message: "ok", data: { token: "mock.jwt.refreshed", expiresIn: 7200 } }
  },
  {
    id: "mock-orders",
    api: "/api/orders",
    method: "POST",
    status: 200,
    scene: "下单成功",
    delay: 150,
    response: { code: 0, message: "created", data: { orderNo: "MOCK202606150001", amount: 23900, currency: "CNY", stockLocked: true } }
  },
  {
    id: "mock-payment",
    api: "/api/payments/callback",
    method: "POST",
    status: 200,
    scene: "回调成功",
    delay: 200,
    response: { code: 0, message: "processed", data: { paymentNo: "PAY-MOCK-8801", duplicate: false, shipped: true } }
  },
  {
    id: "mock-profile",
    api: "/api/profile",
    method: "PATCH",
    status: 200,
    scene: "资料保存",
    delay: 100,
    response: { code: 0, message: "saved", data: { id: 1032, nickname: "Auto Tester", synced: true } }
  },
  {
    id: "mock-email",
    api: "/api/profile/email",
    method: "POST",
    status: 202,
    scene: "邮件排队",
    delay: 500,
    response: { code: 0, message: "queued", data: { taskId: "MAIL-MOCK-4012", retryAfter: 15 } }
  },
  {
    id: "mock-security",
    api: "/api/profile/security",
    method: "GET",
    status: 200,
    scene: "安全信息",
    delay: 90,
    response: { code: 0, message: "ok", data: { phone: "138****5521", identityNo: "310***********082X" } }
  },
  {
    id: "mock-notice",
    api: "/api/profile/notice",
    method: "PATCH",
    status: 200,
    scene: "通知偏好",
    delay: 110,
    response: { code: 0, message: "saved", data: { marketing: false, system: true } }
  }
];

let reports = [
  { id: "RPT-AUTH-001", name: "登录与权限校验报告", suiteId: "auth", project: "Web 应用回归", passRate: 75, failed: 1, duration: 1542, owner: "QA-01", status: "待复核" },
  { id: "RPT-ORD-001", name: "订单创建与支付回调报告", suiteId: "order", project: "交易链路", passRate: 100, failed: 0, duration: 1745, owner: "QA-03", status: "已归档" },
  { id: "RPT-PRO-001", name: "资料维护与安全策略报告", suiteId: "profile", project: "会员中心", passRate: 75, failed: 1, duration: 1488, owner: "QA-02", status: "待处理" }
];

let environments = [
  { id: "dev", name: "Dev", host: "https://dev-api.example.test", token: "auto-dev-token", variables: "tenant=dev; region=cn", status: "正常" },
  { id: "test", name: "Test", host: "https://test-api.example.test", token: "auto-test-token", variables: "tenant=test; region=cn", status: "正常" },
  { id: "prod", name: "Prod", host: "https://api.example.com", token: "readonly-prod-token", variables: "readonly=true", status: "只读" }
];

let roles = [
  { id: "role-admin", role: "管理员", scope: "全局配置、成员权限、系统日志", count: 2, status: "启用" },
  { id: "role-lead", role: "测试负责人", scope: "项目、套件、报告、Mock", count: 6, status: "启用" },
  { id: "role-runner", role: "执行人员", scope: "用例查看、执行、报告查看", count: 18, status: "启用" }
];

const state = {
  activeMenu: "dashboard",
  selectedSuiteId: suites[0].id,
  env: "dev",
  filter: "all",
  activeTab: "result",
  running: false,
  runSequence: 0,
  lastRunStatus: "idle",
  lastRunId: "RUN-0000",
  logs: []
};

const el = {
  mainMenu: document.querySelector("#mainMenu"),
  suiteList: document.querySelector("#suiteList"),
  suiteSearch: document.querySelector("#suiteSearch"),
  sideTitle: document.querySelector("#sideTitle"),
  projectName: document.querySelector("#projectName"),
  suiteTitle: document.querySelector("#suiteTitle"),
  metricLabelOne: document.querySelector("#metricLabelOne"),
  metricLabelTwo: document.querySelector("#metricLabelTwo"),
  metricLabelThree: document.querySelector("#metricLabelThree"),
  metricLabelFour: document.querySelector("#metricLabelFour"),
  passRate: document.querySelector("#passRate"),
  caseCount: document.querySelector("#caseCount"),
  avgTime: document.querySelector("#avgTime"),
  bugCount: document.querySelector("#bugCount"),
  contentArea: document.querySelector("#contentArea"),
  runBtn: document.querySelector("#runBtn"),
  resetBtn: document.querySelector("#resetBtn"),
  toast: document.querySelector("#toast"),
  modalRoot: document.querySelector("#modalRoot")
};

const formSchemas = {
  projects: {
    title: "项目",
    idPrefix: "PRJ",
    fields: [
      { name: "name", label: "项目名称", type: "text", required: true },
      { name: "owner", label: "负责人", type: "text", required: true },
      { name: "modules", label: "模块数", type: "number", required: true },
      { name: "suites", label: "套件数", type: "number", required: true },
      { name: "rate", label: "通过率", type: "number", required: true },
      { name: "status", label: "状态", type: "select", options: ["活跃", "观察", "停用"] },
      { name: "description", label: "说明", type: "textarea" }
    ]
  },
  cases: {
    title: "用例",
    idPrefix: "TC",
    fields: [
      { name: "suiteId", label: "所属套件", type: "select", options: () => suites.map((suite) => ({ value: suite.id, label: suite.name })) },
      { name: "title", label: "用例名称", type: "text", required: true },
      { name: "api", label: "接口路径", type: "text", required: true },
      { name: "method", label: "请求方法", type: "select", options: ["GET", "POST", "PATCH", "PUT", "DELETE"] },
      { name: "priority", label: "优先级", type: "select", options: ["P0", "P1", "P2"] },
      { name: "status", label: "状态", type: "select", options: ["passed", "failed", "pending"] },
      { name: "duration", label: "耗时 ms", type: "number", required: true },
      { name: "assertion", label: "断言", type: "textarea" }
    ]
  },
  suites: {
    title: "测试套件",
    idPrefix: "SUITE",
    fields: [
      { name: "name", label: "套件名称", type: "text", required: true },
      { name: "project", label: "所属项目", type: "select", options: () => projects.map((project) => project.name) },
      { name: "owner", label: "负责人", type: "text", required: true },
      { name: "tag", label: "级别", type: "select", options: ["P0", "P1", "P2"] },
      { name: "type", label: "类型", type: "select", options: ["冒烟", "回归", "自定义"] },
      { name: "modules", label: "覆盖模块", type: "text", required: true },
      { name: "schedule", label: "执行计划", type: "text" }
    ]
  },
  mock: {
    title: "Mock 接口",
    idPrefix: "MOCK",
    fields: [
      { name: "api", label: "接口路径", type: "text", required: true },
      { name: "method", label: "请求方法", type: "select", options: ["GET", "POST", "PATCH", "PUT", "DELETE"] },
      { name: "status", label: "HTTP 状态", type: "number", required: true },
      { name: "scene", label: "场景", type: "text", required: true },
      { name: "delay", label: "延迟 ms", type: "number", required: true },
      { name: "responseText", label: "响应 JSON", type: "textarea", required: true }
    ]
  },
  reports: {
    title: "测试报告",
    idPrefix: "RPT",
    fields: [
      { name: "name", label: "报告名称", type: "text", required: true },
      { name: "suiteId", label: "关联套件", type: "select", options: () => suites.map((suite) => ({ value: suite.id, label: suite.name })) },
      { name: "project", label: "项目", type: "text", required: true },
      { name: "passRate", label: "通过率", type: "number", required: true },
      { name: "failed", label: "失败数", type: "number", required: true },
      { name: "duration", label: "耗时 ms", type: "number", required: true },
      { name: "owner", label: "负责人", type: "text", required: true },
      { name: "status", label: "状态", type: "select", options: ["待处理", "待复核", "已归档"] }
    ]
  },
  environments: {
    title: "环境",
    idPrefix: "ENV",
    fields: [
      { name: "name", label: "环境名", type: "text", required: true },
      { name: "host", label: "域名", type: "text", required: true },
      { name: "token", label: "Token", type: "text", required: true },
      { name: "variables", label: "全局变量", type: "textarea" },
      { name: "status", label: "状态", type: "select", options: ["正常", "只读", "停用"] }
    ]
  },
  settings: {
    title: "角色",
    idPrefix: "ROLE",
    fields: [
      { name: "role", label: "角色名称", type: "text", required: true },
      { name: "scope", label: "权限范围", type: "textarea", required: true },
      { name: "count", label: "成员数", type: "number", required: true },
      { name: "status", label: "状态", type: "select", options: ["启用", "停用"] }
    ]
  }
};

function getSuite() {
  return suites.find((suite) => suite.id === state.selectedSuiteId) || suites[0];
}

function getAllCases() {
  return suites.flatMap((suite) => suite.cases.map((testCase) => ({ ...testCase, suiteId: suite.id, suiteName: suite.name, project: suite.project })));
}

function getVisibleCases() {
  const suite = getSuite();
  if (!suite) return [];
  if (state.filter === "all") return suite.cases;
  return suite.cases.filter((testCase) => testCase.status === state.filter);
}

function getMockResponse(api) {
  const endpoint = mockEndpoints.find((item) => item.api === api);
  if (!endpoint) return { status: 404, headers: { "x-mock-source": "frontend", "content-type": "application/json" }, body: { code: "MOCK_NOT_FOUND" } };
  return {
    status: Number(endpoint.status),
    delay: Number(endpoint.delay),
    scene: endpoint.scene,
    headers: { "x-mock-source": "frontend", "content-type": "application/json" },
    body: endpoint.response
  };
}

function getPassRate(cases) {
  if (!cases.length) return 0;
  const passed = cases.filter((testCase) => testCase.status === "passed").length;
  return Math.round((passed / cases.length) * 100);
}

function formatDuration(value) {
  return `${Number(value || 0)}ms`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function statusText(status) {
  const labels = {
    passed: "通过",
    failed: "失败",
    running: "运行中",
    pending: "待执行"
  };
  return labels[status] || status;
}

function statusClass(value) {
  if (["活跃", "正常", "启用", "已归档", "passed", "100"].includes(String(value))) return "passed";
  if (["观察", "只读", "待复核", "running", "202"].includes(String(value))) return "running";
  if (["停用", "待处理", "failed"].includes(String(value)) || Number(value) >= 400) return "failed";
  return "pending";
}

function badge(value) {
  return `<span class="case-status ${statusClass(value)}">${escapeHtml(statusText(value))}</span>`;
}

function getActiveMenu() {
  return menuItems.find((item) => item.id === state.activeMenu) || menuItems[0];
}

function getCrudTitle(menuId = state.activeMenu) {
  return formSchemas[menuId]?.title || getActiveMenu().label;
}

function setHeader(title, subtitle) {
  el.projectName.textContent = subtitle;
  el.suiteTitle.textContent = title;
}

function setMetrics(labels, values) {
  [el.metricLabelOne, el.metricLabelTwo, el.metricLabelThree, el.metricLabelFour].forEach((node, index) => {
    node.textContent = labels[index];
  });
  [el.passRate, el.caseCount, el.avgTime, el.bugCount].forEach((node, index) => {
    node.textContent = values[index];
  });
}

function renderMainMenu() {
  el.mainMenu.innerHTML = menuItems.map((item) => `
    <button class="menu-item ${item.id === state.activeMenu ? "active" : ""}" type="button" data-menu-id="${item.id}">
      <span class="menu-icon" aria-hidden="true">${item.icon}</span>
      <span>${item.label}</span>
    </button>
  `).join("");
}

function getSidebarItems() {
  const query = el.suiteSearch.value.trim().toLowerCase();
  const activeMenu = getActiveMenu();
  el.sideTitle.textContent = `${activeMenu.label}快捷列表`;

  const factories = {
    dashboard: () => suites.map((suite) => ({
      id: suite.id,
      title: suite.name,
      meta: `${suite.project} · ${suite.owner}`,
      stat: `${getPassRate(suite.cases)}%`,
      type: "suite"
    })),
    projects: () => projects.map((project) => ({
      id: project.id,
      title: project.name,
      meta: `${project.owner} · ${project.modules} 个模块`,
      stat: project.status,
      type: "project"
    })),
    cases: () => getAllCases().map((testCase) => ({
      id: testCase.id,
      title: testCase.title,
      meta: `${testCase.priority} · ${testCase.suiteName}`,
      stat: statusText(testCase.status),
      type: "case"
    })),
    suites: () => suites.map((suite) => ({
      id: suite.id,
      title: suite.name,
      meta: `${suite.cases.length} 条用例 · ${suite.modules.join("/")}`,
      stat: suite.tag,
      type: "suite"
    })),
    execution: () => suites.map((suite) => ({
      id: suite.id,
      title: suite.name,
      meta: `${suite.owner} · ${state.env.toUpperCase()}`,
      stat: `${suite.cases.length} 条`,
      type: "suite"
    })),
    mock: () => mockEndpoints.map((endpoint) => ({
      id: endpoint.id,
      title: endpoint.api,
      meta: `${endpoint.method} · ${endpoint.scene}`,
      stat: endpoint.status,
      type: "mock"
    })),
    reports: () => reports.map((report) => ({
      id: report.id,
      title: report.name,
      meta: `${report.project} · ${report.owner}`,
      stat: `${report.passRate}%`,
      type: "report"
    })),
    environments: () => environments.map((env) => ({
      id: env.id,
      title: env.name,
      meta: env.host,
      stat: env.status,
      type: "env"
    })),
    settings: () => roles.map((role) => ({
      id: role.id,
      title: role.role,
      meta: role.scope,
      stat: `${role.count} 人`,
      type: "role"
    }))
  };

  return (factories[state.activeMenu] ? factories[state.activeMenu]() : factories.dashboard()).filter((item) => {
    const source = `${item.title} ${item.meta} ${item.stat}`.toLowerCase();
    return source.includes(query);
  });
}

function renderSidebarList() {
  const items = getSidebarItems();
  el.suiteList.innerHTML = items.map((item) => {
    const active = item.type === "suite" && item.id === state.selectedSuiteId;
    return `
      <button class="suite-item ${active ? "active" : ""}" type="button" data-side-type="${item.type}" data-side-id="${escapeHtml(item.id)}">
        <span class="suite-top">
          <span class="suite-name">${escapeHtml(item.title)}</span>
          <span class="badge">${escapeHtml(item.stat)}</span>
        </span>
        <span class="suite-sub">
          <span>${escapeHtml(item.meta)}</span>
        </span>
      </button>
    `;
  }).join("");
}

function renderDashboard() {
  const allCases = getAllCases();
  const failedCases = allCases.filter((testCase) => testCase.status === "failed");
  const totalDuration = allCases.reduce((sum, testCase) => sum + Number(testCase.duration || 0), 0);
  setHeader("质量概览", "工作台");
  setMetrics(
    ["总体通过率", "自动化用例", "平均耗时", "待处理失败"],
    [`${getPassRate(allCases)}%`, `${allCases.length}`, formatDuration(Math.round(totalDuration / Math.max(allCases.length, 1))), `${failedCases.length}`]
  );

  el.contentArea.innerHTML = `
    <section class="overview-grid">
      <div class="panel">
        <div class="panel-head">
          <div>
            <h3>今日执行</h3>
            <p>按套件聚合的最近一次 mock 运行结果</p>
          </div>
          <div class="panel-actions">
            <button class="small-btn" type="button" data-open-menu="execution">进入执行中心</button>
          </div>
        </div>
        <div class="data-list">
          ${suites.map((suite) => `
            <div class="data-row">
              <div>
                <strong>${escapeHtml(suite.name)}</strong>
                <span>${escapeHtml(suite.project)} · ${escapeHtml(suite.owner)}</span>
              </div>
              ${badge(`${getPassRate(suite.cases)}`)}
            </div>
          `).join("")}
        </div>
      </div>
      <div class="panel">
        <div class="panel-head">
          <div>
            <h3>失败队列</h3>
            <p>优先处理 P0/P1 阻塞项</p>
          </div>
          <div class="panel-actions">
            <button class="small-btn" type="button" data-open-menu="cases">维护用例</button>
          </div>
        </div>
        <div class="data-list">
          ${failedCases.map((testCase) => `
            <div class="data-row">
              <div>
                <strong>${escapeHtml(testCase.title)}</strong>
                <span>${escapeHtml(testCase.id)} · ${escapeHtml(testCase.project)}</span>
              </div>
              <span class="badge">${escapeHtml(testCase.priority)}</span>
            </div>
          `).join("") || emptyState("暂无失败用例")}
        </div>
      </div>
    </section>
  `;
}

function renderProjects() {
  const avgRate = Math.round(projects.reduce((sum, item) => sum + Number(item.rate || 0), 0) / Math.max(projects.length, 1));
  setHeader("项目管理", "项目、模块与负责人");
  setMetrics(["项目数", "模块数", "平均通过率", "活跃项目"], [`${projects.length}`, `${projects.reduce((sum, item) => sum + Number(item.modules || 0), 0)}`, `${avgRate}%`, `${projects.filter((item) => item.status === "活跃").length}`]);
  el.contentArea.innerHTML = tablePanel({
    title: "项目列表",
    meta: "项目级配置与质量负责人",
    menuId: "projects",
    headers: ["项目", "负责人", "模块", "套件", "状态", "操作"],
    rows: projects.map((project) => ({
      id: project.id,
      cells: [project.name, project.owner, project.modules, project.suites, badge(project.status)]
    }))
  });
}

function renderCaseLibrary() {
  const allCases = getAllCases();
  const p0Count = allCases.filter((testCase) => testCase.priority === "P0").length;
  setHeader("用例库", "用例、标签与断言");
  setMetrics(["用例总数", "P0 用例", "失败用例", "覆盖项目"], [`${allCases.length}`, `${p0Count}`, `${allCases.filter((testCase) => testCase.status === "failed").length}`, `${projects.length}`]);
  el.contentArea.innerHTML = tablePanel({
    title: "用例列表",
    meta: "维护自动化用例、请求接口和断言规则",
    menuId: "cases",
    headers: ["编号", "用例", "套件", "接口", "状态", "操作"],
    rows: allCases.map((testCase) => ({
      id: `${testCase.suiteId}::${testCase.id}`,
      cells: [testCase.id, testCase.title, testCase.suiteName, `${testCase.method} ${testCase.api}`, badge(testCase.status)]
    }))
  });
}

function renderSuites() {
  setHeader("测试套件", "冒烟、回归与自定义组合");
  setMetrics(["套件数", "最高通过率", "阻塞缺陷", "负责人"], [`${suites.length}`, `${Math.max(...suites.map((suite) => getPassRate(suite.cases)), 0)}%`, `${suites.reduce((sum, suite) => sum + Number(suite.bugs || 0), 0)}`, `${new Set(suites.map((suite) => suite.owner)).size}`]);
  el.contentArea.innerHTML = tablePanel({
    title: "套件列表",
    meta: "配置套件范围、优先级和执行顺序",
    menuId: "suites",
    headers: ["套件", "项目", "模块", "用例数", "通过率", "操作"],
    rows: suites.map((suite) => ({
      id: suite.id,
      cells: [suite.name, suite.project, suite.modules.join(" / "), suite.cases.length, badge(`${getPassRate(suite.cases)}%`)]
    }))
  });
}

function renderExecutionCenter() {
  const suite = getSuite();
  if (!suite) {
    setHeader("执行中心", "暂无测试套件");
    setMetrics(["通过率", "用例数", "平均耗时", "阻塞缺陷"], ["0%", "0", "0ms", "0"]);
    el.contentArea.innerHTML = `<section class="single-panel"><div class="panel">${emptyState("请先在测试套件中新增套件")}</div></section>`;
    return;
  }
  const totalDuration = suite.cases.reduce((sum, testCase) => sum + Number(testCase.duration || 0), 0);
  setHeader("执行中心", `${suite.project} · ${suite.name}`);
  setMetrics(["通过率", "用例数", "平均耗时", "阻塞缺陷"], [`${getPassRate(suite.cases)}%`, `${suite.cases.length}`, formatDuration(Math.round(totalDuration / Math.max(suite.cases.length, 1))), `${suite.bugs}`]);
  el.contentArea.innerHTML = `
    <section class="workbench">
      <div class="panel case-panel">
        <div class="panel-head">
          <div>
            <h3>测试用例</h3>
            <p id="suiteMeta">${escapeHtml(suite.modules.join(" / "))} · ${escapeHtml(suite.owner)} · ${state.env.toUpperCase()}</p>
          </div>
          <div class="filters" role="group" aria-label="用例过滤">
            <button class="chip ${state.filter === "all" ? "active" : ""}" type="button" data-filter="all">全部</button>
            <button class="chip ${state.filter === "passed" ? "active" : ""}" type="button" data-filter="passed">通过</button>
            <button class="chip ${state.filter === "failed" ? "active" : ""}" type="button" data-filter="failed">失败</button>
          </div>
        </div>
        <div id="caseTable" class="case-table" role="table" aria-label="用例列表"></div>
      </div>

      <div class="panel result-panel">
        <div class="tabs" role="tablist" aria-label="结果视图">
          <button class="tab ${state.activeTab === "result" ? "active" : ""}" type="button" data-tab="result">结果</button>
          <button class="tab ${state.activeTab === "mock" ? "active" : ""}" type="button" data-tab="mock">Mock 响应</button>
          <button class="tab ${state.activeTab === "logs" ? "active" : ""}" type="button" data-tab="logs">日志</button>
        </div>

        <div id="resultView" class="tab-view ${state.activeTab === "result" ? "active" : ""}">
          <div class="status-strip">
            <span id="runStatus" class="run-status ${state.lastRunStatus}">${state.lastRunStatus === "idle" ? "待运行" : statusText(state.lastRunStatus)}</span>
            <span id="runId">${state.lastRunId}</span>
          </div>
          <div id="timeline" class="timeline"></div>
        </div>

        <div id="mockView" class="tab-view ${state.activeTab === "mock" ? "active" : ""}">
          <div class="mock-head">
            <select id="mockSelect" aria-label="选择 mock 接口"></select>
            <button id="copyMockBtn" class="icon-btn" type="button" aria-label="复制响应">
              <span class="icon" aria-hidden="true">⧉</span>
            </button>
          </div>
          <pre id="mockBody" class="mock-body"></pre>
        </div>

        <div id="logsView" class="tab-view ${state.activeTab === "logs" ? "active" : ""}">
          <div id="logs" class="logs" aria-live="polite"></div>
        </div>
      </div>
    </section>
  `;
  renderExecutionDetails();
}

function renderMockManager() {
  const successCount = mockEndpoints.filter((endpoint) => Number(endpoint.status) < 400).length;
  setHeader("Mock 管理", "接口响应、异常场景与延迟模拟");
  setMetrics(["接口数", "成功响应", "异常响应", "平均延迟"], [`${mockEndpoints.length}`, `${successCount}`, `${mockEndpoints.length - successCount}`, formatDuration(Math.round(mockEndpoints.reduce((sum, item) => sum + Number(item.delay || 0), 0) / Math.max(mockEndpoints.length, 1)))]);
  const preview = mockEndpoints[0];
  el.contentArea.innerHTML = `
    <section class="overview-grid wide-left">
      ${tablePanel({
        title: "Mock 接口",
        meta: "维护请求匹配、响应模板和异常场景",
        menuId: "mock",
        headers: ["接口", "方法", "状态", "场景", "操作"],
        rows: mockEndpoints.map((endpoint) => ({
          id: endpoint.id,
          cells: [endpoint.api, endpoint.method, badge(endpoint.status), endpoint.scene]
        })),
        returnOnly: true
      })}
      <div class="panel">
        <div class="panel-head">
          <div>
            <h3>响应预览</h3>
            <p>默认展示第一条 Mock 返回体</p>
          </div>
        </div>
        <pre class="mock-body static-mock">${escapeHtml(JSON.stringify(preview ? { endpoint: preview.api, response: getMockResponse(preview.api) } : {}, null, 2))}</pre>
      </div>
    </section>
  `;
}

function renderReports() {
  setHeader("测试报告", "执行报告、趋势与失败分析");
  setMetrics(["报告数", "总体通过率", "失败数", "可导出"], [`${reports.length}`, `${Math.round(reports.reduce((sum, report) => sum + Number(report.passRate || 0), 0) / Math.max(reports.length, 1))}%`, `${reports.reduce((sum, report) => sum + Number(report.failed || 0), 0)}`, "PDF"]);
  el.contentArea.innerHTML = tablePanel({
    title: "最近报告",
    meta: "按测试套件生成的执行报告",
    menuId: "reports",
    headers: ["报告", "项目", "通过率", "失败", "状态", "操作"],
    rows: reports.map((report) => ({
      id: report.id,
      cells: [report.name, report.project, badge(`${report.passRate}%`), report.failed, badge(report.status)]
    }))
  });
}

function renderEnvironments() {
  setHeader("环境管理", "域名、Header、Token 与全局变量");
  setMetrics(["环境数", "当前环境", "可写环境", "变量组"], [`${environments.length}`, state.env.toUpperCase(), `${environments.filter((env) => env.status === "正常").length}`, `${environments.length}`]);
  el.contentArea.innerHTML = tablePanel({
    title: "环境配置",
    meta: "运行时会把当前环境写入 mock 请求对象",
    menuId: "environments",
    headers: ["环境", "域名", "Token", "状态", "操作"],
    rows: environments.map((env) => ({
      id: env.id,
      cells: [env.name, env.host, env.token, badge(env.status)]
    }))
  });
}

function renderSettings() {
  setHeader("系统设置", "角色、权限与平台配置");
  setMetrics(["角色数", "用户数", "操作日志", "通知渠道"], [`${roles.length}`, `${roles.reduce((sum, role) => sum + Number(role.count || 0), 0)}`, "128", "3"]);
  el.contentArea.innerHTML = tablePanel({
    title: "角色权限",
    meta: "MVP 阶段保留基础角色和操作范围",
    menuId: "settings",
    headers: ["角色", "权限范围", "成员数", "状态", "操作"],
    rows: roles.map((role) => ({
      id: role.id,
      cells: [role.role, role.scope, role.count, badge(role.status)]
    }))
  });
}

function emptyState(text) {
  return `<div class="empty-state">${escapeHtml(text)}</div>`;
}

function tablePanel({ title, meta, headers, rows, menuId, returnOnly = false }) {
  const canCreate = Boolean(formSchemas[menuId]);
  const markup = `
    <div class="panel table-panel">
      <div class="panel-head">
        <div>
          <h3>${escapeHtml(title)}</h3>
          <p>${escapeHtml(meta)}</p>
        </div>
        <div class="panel-actions">
          ${canCreate ? `<button class="small-btn primary-mini" type="button" data-action="create" data-menu="${menuId}">新增${escapeHtml(getCrudTitle(menuId))}</button>` : ""}
        </div>
      </div>
      <div class="simple-table" role="table" style="--columns: ${headers.length}">
        <div class="simple-row header" role="row">
          ${headers.map((header) => `<div role="columnheader">${escapeHtml(header)}</div>`).join("")}
        </div>
        ${rows.length ? rows.map((row) => `
          <div class="simple-row" role="row" data-row-id="${escapeHtml(row.id)}" data-menu="${menuId}">
            ${row.cells.map((cell) => `<div role="cell">${cell}</div>`).join("")}
            <div role="cell" class="row-actions">
              <button class="text-btn" type="button" data-action="view" data-menu="${menuId}" data-id="${escapeHtml(row.id)}">查看</button>
              <button class="text-btn" type="button" data-action="edit" data-menu="${menuId}" data-id="${escapeHtml(row.id)}">编辑</button>
              <button class="text-btn danger" type="button" data-action="delete" data-menu="${menuId}" data-id="${escapeHtml(row.id)}">删除</button>
            </div>
          </div>
        `).join("") : `<div class="simple-row empty-row" role="row"><div role="cell">${emptyState("暂无数据")}</div></div>`}
      </div>
    </div>
  `;
  return returnOnly ? markup : `<section class="single-panel">${markup}</section>`;
}

function renderExecutionDetails(runningCaseId = "") {
  const caseTable = document.querySelector("#caseTable");
  const timeline = document.querySelector("#timeline");
  const mockSelect = document.querySelector("#mockSelect");
  const logs = document.querySelector("#logs");
  if (!caseTable || !timeline || !mockSelect || !logs) return;

  caseTable.innerHTML = renderCaseRows(runningCaseId);
  timeline.innerHTML = renderTimelineItems(runningCaseId);
  renderMockOptions();
  renderLogs();
  setRunStatus(state.running ? "running" : state.lastRunStatus, state.lastRunId);
}

function renderCaseRows(runningCaseId = "") {
  const rows = getVisibleCases().map((testCase, index) => {
    const status = runningCaseId === testCase.id ? "running" : testCase.status;
    return `
      <div class="case-row" role="row">
        <div class="case-index" role="cell">${String(index + 1).padStart(2, "0")}</div>
        <div class="case-title" role="cell">
          <strong>${escapeHtml(testCase.title)}</strong>
          <span class="case-meta">${escapeHtml(testCase.id)} · ${escapeHtml(testCase.method)} ${escapeHtml(testCase.api)}</span>
        </div>
        <div role="cell"><span class="case-status ${status}">${statusText(status)}</span></div>
        <div role="cell">${escapeHtml(testCase.priority)}</div>
        <div class="case-duration" role="cell">${formatDuration(testCase.duration)}</div>
      </div>
    `;
  });

  return `
    <div class="case-row header" role="row">
      <div role="columnheader">#</div>
      <div role="columnheader">用例</div>
      <div role="columnheader">状态</div>
      <div role="columnheader">级别</div>
      <div role="columnheader">耗时</div>
    </div>
    ${rows.join("") || emptyState("当前筛选没有用例")}
  `;
}

function renderTimelineItems(activeCaseId = "") {
  const suite = getSuite();
  return suite.cases.map((testCase) => {
    const status = activeCaseId === testCase.id ? "running" : testCase.status;
    return `
      <div class="timeline-item">
        <span class="timeline-dot ${status}" aria-hidden="true"></span>
        <div>
          <strong>${escapeHtml(testCase.id)} · ${statusText(status)}</strong>
          <small>${escapeHtml(testCase.method)} ${escapeHtml(testCase.api)} · ${formatDuration(testCase.duration)}</small>
          <p>${escapeHtml(testCase.assertion)}</p>
        </div>
      </div>
    `;
  }).join("");
}

function renderMockOptions() {
  const mockSelect = document.querySelector("#mockSelect");
  if (!mockSelect) return;
  const suite = getSuite();
  const apis = [...new Set(suite.cases.map((testCase) => testCase.api))];
  const currentValue = mockSelect.value;
  mockSelect.innerHTML = apis.map((api) => `<option value="${escapeHtml(api)}">${escapeHtml(api)}</option>`).join("");
  if (apis.includes(currentValue)) {
    mockSelect.value = currentValue;
  }
  renderMockBody();
}

function renderMockBody() {
  const mockSelect = document.querySelector("#mockSelect");
  const mockBody = document.querySelector("#mockBody");
  if (!mockSelect || !mockBody) return;
  const api = mockSelect.value || getSuite().cases[0]?.api || "";
  const payload = getMockResponse(api);
  mockBody.textContent = JSON.stringify({
    request: {
      env: state.env,
      method: getSuite().cases.find((testCase) => testCase.api === api)?.method || "GET",
      url: api
    },
    response: payload
  }, null, 2);
}

function renderLogs() {
  const logs = document.querySelector("#logs");
  if (!logs) return;
  logs.innerHTML = state.logs.map((log) => `
    <div class="log-line">
      <span>${escapeHtml(log.time)}</span>
      <span class="log-level ${escapeHtml(log.level)}">${escapeHtml(log.level.toUpperCase())}</span>
      <span>${escapeHtml(log.message)}</span>
    </div>
  `).join("");
}

function setRunStatus(status, runId = "") {
  const runStatus = document.querySelector("#runStatus");
  const runIdNode = document.querySelector("#runId");
  if (!runStatus || !runIdNode) return;
  runStatus.className = `run-status ${status}`;
  runStatus.textContent = status === "idle" ? "待运行" : statusText(status);
  if (runId) {
    runIdNode.textContent = runId;
  }
}

function addLog(level, message) {
  state.logs = [
    {
      time: new Date().toLocaleTimeString("zh-CN", { hour12: false }),
      level,
      message
    },
    ...state.logs
  ].slice(0, 80);
  renderLogs();
}

function wait(ms) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, ms);
  });
}

async function runSuite() {
  if (state.running) return;
  if (state.activeMenu !== "execution") {
    state.activeMenu = "execution";
    renderApp();
  }
  state.running = true;
  state.runSequence += 1;
  const suite = getSuite();
  const runId = `RUN-${String(state.runSequence).padStart(4, "0")}`;
  state.lastRunStatus = "running";
  state.lastRunId = runId;
  setRunStatus("running", runId);
  el.runBtn.disabled = true;
  addLog("info", `${runId} ${suite.name} 在 ${state.env.toUpperCase()} 环境开始执行`);

  for (const testCase of suite.cases) {
    renderExecutionDetails(testCase.id);
    setRunStatus("running", runId);
    addLog("info", `${testCase.id} 调用 ${testCase.method} ${testCase.api}`);
    await wait(Math.min(Number(testCase.duration || 0), 650));
    const response = getMockResponse(testCase.api);
    addLog(testCase.status === "passed" ? "pass" : "error", `${testCase.id} ${statusText(testCase.status)} · HTTP ${response.status}`);
  }

  const finalStatus = suite.cases.some((testCase) => testCase.status === "failed") ? "failed" : "passed";
  state.running = false;
  state.lastRunStatus = finalStatus;
  state.lastRunId = runId;
  renderExecutionDetails();
  setRunStatus(finalStatus, runId);
  addLog(finalStatus === "passed" ? "pass" : "error", `${runId} 执行完成，通过率 ${getPassRate(suite.cases)}%`);
  el.runBtn.disabled = false;
}

function resetRun() {
  if (state.running) return;
  state.logs = [];
  state.runSequence = 0;
  state.lastRunStatus = "idle";
  state.lastRunId = "RUN-0000";
  setRunStatus("idle", "RUN-0000");
  renderExecutionDetails();
  showToast("运行记录已重置");
}

function getRecord(menuId, id) {
  if (menuId === "projects") return projects.find((item) => item.id === id);
  if (menuId === "suites") return suites.find((item) => item.id === id);
  if (menuId === "mock") return mockEndpoints.find((item) => item.id === id);
  if (menuId === "reports") return reports.find((item) => item.id === id);
  if (menuId === "environments") return environments.find((item) => item.id === id);
  if (menuId === "settings") return roles.find((item) => item.id === id);
  if (menuId === "cases") {
    const [suiteId, caseId] = id.split("::");
    const suite = suites.find((item) => item.id === suiteId);
    const testCase = suite?.cases.find((item) => item.id === caseId);
    return testCase ? { ...testCase, suiteId } : null;
  }
  return null;
}

function getRecordForForm(menuId, id) {
  const record = getRecord(menuId, id);
  if (!record) return null;
  if (menuId === "suites") return { ...record, modules: record.modules.join(" / ") };
  if (menuId === "mock") return { ...record, responseText: JSON.stringify(record.response, null, 2) };
  return record;
}

function createDefaultRecord(menuId) {
  const schema = formSchemas[menuId];
  const id = `${schema.idPrefix}-${Date.now().toString(36).toUpperCase()}`;
  const defaults = {
    projects: { id, name: "新项目", owner: "QA", modules: 1, suites: 0, rate: 0, status: "观察", description: "" },
    cases: { id: `TC-${Date.now().toString().slice(-5)}`, suiteId: state.selectedSuiteId, title: "新自动化用例", api: "/api/new", method: "GET", priority: "P1", duration: 300, status: "pending", assertion: "校验响应结构" },
    suites: { id, name: "新测试套件", project: projects[0]?.name || "默认项目", owner: "QA", tag: "P1", modules: "默认模块", type: "自定义", schedule: "手动执行" },
    mock: { id, api: "/api/new", method: "GET", status: 200, scene: "默认成功", delay: 100, responseText: JSON.stringify({ code: 0, message: "ok", data: {} }, null, 2) },
    reports: { id, name: "新测试报告", suiteId: suites[0]?.id || "", project: projects[0]?.name || "默认项目", passRate: 0, failed: 0, duration: 0, owner: "QA", status: "待处理" },
    environments: { id: id.toLowerCase(), name: "New", host: "https://new-api.example.test", token: "token", variables: "", status: "正常" },
    settings: { id, role: "新角色", scope: "查看", count: 0, status: "启用" }
  };
  return defaults[menuId];
}

function normalizeRecord(menuId, values, existingId) {
  if (menuId === "projects") {
    return {
      id: existingId || `project-${Date.now().toString(36)}`,
      name: values.name,
      owner: values.owner,
      modules: Number(values.modules || 0),
      suites: Number(values.suites || 0),
      rate: Number(values.rate || 0),
      status: values.status,
      description: values.description || ""
    };
  }
  if (menuId === "cases") {
    return {
      id: existingId?.split("::")[1] || values.id || `TC-${Date.now().toString().slice(-5)}`,
      suiteId: values.suiteId,
      title: values.title,
      api: values.api,
      method: values.method,
      priority: values.priority,
      duration: Number(values.duration || 0),
      status: values.status,
      assertion: values.assertion || ""
    };
  }
  if (menuId === "suites") {
    return {
      id: existingId || `suite-${Date.now().toString(36)}`,
      name: values.name,
      project: values.project,
      owner: values.owner,
      tag: values.tag,
      modules: String(values.modules || "").split(/[\/,，、]/).map((item) => item.trim()).filter(Boolean),
      bugs: Number(values.bugs || 0),
      type: values.type,
      schedule: values.schedule || "手动执行",
      cases: getRecord("suites", existingId)?.cases || []
    };
  }
  if (menuId === "mock") {
    let parsed;
    try {
      parsed = JSON.parse(values.responseText || "{}");
    } catch (error) {
      throw new Error("响应 JSON 格式不正确");
    }
    return {
      id: existingId || `mock-${Date.now().toString(36)}`,
      api: values.api,
      method: values.method,
      status: Number(values.status || 200),
      scene: values.scene,
      delay: Number(values.delay || 0),
      response: parsed
    };
  }
  if (menuId === "reports") {
    return {
      id: existingId || `report-${Date.now().toString(36)}`,
      name: values.name,
      suiteId: values.suiteId,
      project: values.project,
      passRate: Number(values.passRate || 0),
      failed: Number(values.failed || 0),
      duration: Number(values.duration || 0),
      owner: values.owner,
      status: values.status
    };
  }
  if (menuId === "environments") {
    return {
      id: existingId || values.name.toLowerCase(),
      name: values.name,
      host: values.host,
      token: values.token,
      variables: values.variables || "",
      status: values.status
    };
  }
  if (menuId === "settings") {
    return {
      id: existingId || `role-${Date.now().toString(36)}`,
      role: values.role,
      scope: values.scope,
      count: Number(values.count || 0),
      status: values.status
    };
  }
  return values;
}

function upsertRecord(menuId, values, existingId = "") {
  const record = normalizeRecord(menuId, values, existingId);
  if (menuId === "projects") {
    projects = upsertById(projects, record);
  } else if (menuId === "suites") {
    suites = upsertById(suites, record);
    state.selectedSuiteId = record.id;
  } else if (menuId === "mock") {
    mockEndpoints = upsertById(mockEndpoints, record);
  } else if (menuId === "reports") {
    reports = upsertById(reports, record);
  } else if (menuId === "environments") {
    environments = upsertById(environments, record);
  } else if (menuId === "settings") {
    roles = upsertById(roles, record);
  } else if (menuId === "cases") {
    const targetSuite = suites.find((suite) => suite.id === record.suiteId);
    if (!targetSuite) throw new Error("所属套件不存在");
    if (existingId) {
      const [oldSuiteId, oldCaseId] = existingId.split("::");
      const oldSuite = suites.find((suite) => suite.id === oldSuiteId);
      if (oldSuite && oldSuite.id !== targetSuite.id) {
        oldSuite.cases = oldSuite.cases.filter((item) => item.id !== oldCaseId);
      }
      targetSuite.cases = upsertById(targetSuite.cases, { ...record, id: oldCaseId || record.id });
    } else {
      targetSuite.cases = upsertById(targetSuite.cases, record);
    }
    state.selectedSuiteId = targetSuite.id;
  }
}

function upsertById(list, record) {
  const index = list.findIndex((item) => item.id === record.id);
  if (index >= 0) {
    return list.map((item, itemIndex) => itemIndex === index ? record : item);
  }
  return [record, ...list];
}

function deleteRecord(menuId, id) {
  if (menuId === "projects") projects = projects.filter((item) => item.id !== id);
  if (menuId === "suites") {
    suites = suites.filter((item) => item.id !== id);
    if (state.selectedSuiteId === id) state.selectedSuiteId = suites[0]?.id || "";
  }
  if (menuId === "mock") mockEndpoints = mockEndpoints.filter((item) => item.id !== id);
  if (menuId === "reports") reports = reports.filter((item) => item.id !== id);
  if (menuId === "environments") environments = environments.filter((item) => item.id !== id);
  if (menuId === "settings") roles = roles.filter((item) => item.id !== id);
  if (menuId === "cases") {
    const [suiteId, caseId] = id.split("::");
    const suite = suites.find((item) => item.id === suiteId);
    if (suite) suite.cases = suite.cases.filter((item) => item.id !== caseId);
  }
}

function openForm(menuId, mode, id = "") {
  const schema = formSchemas[menuId];
  if (!schema) return;
  const initial = mode === "create" ? createDefaultRecord(menuId) : getRecordForForm(menuId, id);
  if (!initial) return;
  const readonly = mode === "view";
  const titleMap = { create: "新增", edit: "编辑", view: "查看" };
  el.modalRoot.innerHTML = `
    <div class="modal-backdrop" data-close-modal>
      <div class="modal" role="dialog" aria-modal="true" aria-label="${titleMap[mode]}${schema.title}">
        <div class="modal-head">
          <div>
            <h3>${titleMap[mode]}${schema.title}</h3>
            <p>${readonly ? "查看当前记录配置" : "保存后会立即刷新当前模块数据"}</p>
          </div>
          <button class="icon-btn" type="button" data-close-modal aria-label="关闭">
            <span class="icon" aria-hidden="true">×</span>
          </button>
        </div>
        <form id="crudForm" class="crud-form" data-menu="${menuId}" data-mode="${mode}" data-id="${escapeHtml(id)}">
          ${schema.fields.map((field) => renderField(field, initial, readonly)).join("")}
          <div class="modal-actions">
            <button class="icon-text ghost" type="button" data-close-modal>取消</button>
            ${readonly ? "" : `<button class="icon-text primary" type="submit">保存</button>`}
          </div>
        </form>
      </div>
    </div>
  `;
}

function renderField(field, initial, readonly) {
  const rawValue = initial[field.name] ?? "";
  const value = typeof rawValue === "object" ? JSON.stringify(rawValue, null, 2) : rawValue;
  const disabled = readonly ? "disabled" : "";
  const required = field.required && !readonly ? "required" : "";
  if (field.type === "select") {
    const options = typeof field.options === "function" ? field.options() : field.options;
    return `
      <label class="field">
        <span>${escapeHtml(field.label)}</span>
        <select name="${field.name}" ${disabled} ${required}>
          ${options.map((option) => {
            const optionValue = typeof option === "object" ? option.value : option;
            const optionLabel = typeof option === "object" ? option.label : option;
            return `<option value="${escapeHtml(optionValue)}" ${String(optionValue) === String(value) ? "selected" : ""}>${escapeHtml(optionLabel)}</option>`;
          }).join("")}
        </select>
      </label>
    `;
  }
  if (field.type === "textarea") {
    return `
      <label class="field wide">
        <span>${escapeHtml(field.label)}</span>
        <textarea name="${field.name}" rows="5" ${disabled} ${required}>${escapeHtml(value)}</textarea>
      </label>
    `;
  }
  return `
    <label class="field">
      <span>${escapeHtml(field.label)}</span>
      <input name="${field.name}" type="${field.type}" value="${escapeHtml(value)}" ${disabled} ${required}>
    </label>
  `;
}

function closeModal() {
  el.modalRoot.innerHTML = "";
}

function confirmDelete(menuId, id) {
  const record = getRecord(menuId, id);
  if (!record) return;
  const display = record.name || record.title || record.api || record.role || record.id;
  el.modalRoot.innerHTML = `
    <div class="modal-backdrop" data-close-modal>
      <div class="modal confirm-modal" role="dialog" aria-modal="true" aria-label="删除确认">
        <div class="modal-head">
          <div>
            <h3>删除${escapeHtml(getCrudTitle(menuId))}</h3>
            <p>删除后当前前端 mock 数据会立即移除</p>
          </div>
        </div>
        <div class="confirm-body">确认删除「${escapeHtml(display)}」？</div>
        <div class="modal-actions">
          <button class="icon-text ghost" type="button" data-close-modal>取消</button>
          <button class="icon-text danger-fill" type="button" data-confirm-delete data-menu="${menuId}" data-id="${escapeHtml(id)}">删除</button>
        </div>
      </div>
    </div>
  `;
}

function submitCrudForm(form) {
  const menuId = form.dataset.menu;
  const mode = form.dataset.mode;
  if (mode === "view") return;
  const data = Object.fromEntries(new FormData(form).entries());
  try {
    upsertRecord(menuId, data, form.dataset.id);
  } catch (error) {
    showToast(error.message);
    return;
  }
  closeModal();
  renderApp();
  showToast(`${mode === "create" ? "新增" : "编辑"}${getCrudTitle(menuId)}成功`);
}

function showToast(message) {
  el.toast.textContent = message;
  el.toast.classList.add("show");
  window.setTimeout(() => {
    el.toast.classList.remove("show");
  }, 1800);
}

function renderContent() {
  const renderers = {
    dashboard: renderDashboard,
    projects: renderProjects,
    cases: renderCaseLibrary,
    suites: renderSuites,
    execution: renderExecutionCenter,
    mock: renderMockManager,
    reports: renderReports,
    environments: renderEnvironments,
    settings: renderSettings
  };
  const renderer = renderers[state.activeMenu] || renderDashboard;
  renderer();
}

function renderApp() {
  renderMainMenu();
  renderSidebarList();
  renderContent();
  document.body.dataset.activeMenu = state.activeMenu;
  el.runBtn.textContent = "";
  el.runBtn.insertAdjacentHTML("beforeend", `<span class="icon" aria-hidden="true">▶</span>运行套件`);
  el.resetBtn.textContent = "";
  el.resetBtn.insertAdjacentHTML("beforeend", `<span class="icon" aria-hidden="true">↺</span>重置`);
}

function bindEvents() {
  el.suiteSearch.addEventListener("input", renderSidebarList);

  el.mainMenu.addEventListener("click", (event) => {
    const button = event.target.closest("[data-menu-id]");
    if (!button || state.running) return;
    state.activeMenu = button.dataset.menuId;
    renderApp();
  });

  el.suiteList.addEventListener("click", (event) => {
    const item = event.target.closest("[data-side-id]");
    if (!item || state.running) return;
    if (item.dataset.sideType === "suite") {
      state.selectedSuiteId = item.dataset.sideId;
      if (["dashboard", "reports"].includes(state.activeMenu)) {
        state.activeMenu = "execution";
      }
      state.filter = "all";
      renderApp();
      return;
    }
    showToast(`${item.dataset.sideId} 已选中`);
  });

  document.addEventListener("click", (event) => {
    const actionButton = event.target.closest("[data-action]");
    if (actionButton) {
      const { action, menu, id } = actionButton.dataset;
      if (action === "create") openForm(menu, "create");
      if (action === "view") openForm(menu, "view", id);
      if (action === "edit") openForm(menu, "edit", id);
      if (action === "delete") confirmDelete(menu, id);
      return;
    }

    const confirmButton = event.target.closest("[data-confirm-delete]");
    if (confirmButton) {
      deleteRecord(confirmButton.dataset.menu, confirmButton.dataset.id);
      closeModal();
      renderApp();
      showToast("删除成功");
      return;
    }

    const closeButton = event.target.closest("[data-close-modal]");
    if (closeButton && (event.target === closeButton || closeButton.matches("button"))) {
      closeModal();
      return;
    }

    const openMenuButton = event.target.closest("[data-open-menu]");
    if (openMenuButton) {
      state.activeMenu = openMenuButton.dataset.openMenu;
      renderApp();
      return;
    }

    const envButton = event.target.closest("[data-env]");
    if (envButton && !state.running) {
      state.env = envButton.dataset.env;
      document.querySelectorAll("[data-env]").forEach((item) => {
        item.classList.toggle("active", item === envButton);
      });
      renderApp();
      showToast(`已切换到 ${state.env.toUpperCase()} 环境`);
      return;
    }

    const filterButton = event.target.closest("[data-filter]");
    if (filterButton) {
      state.filter = filterButton.dataset.filter;
      document.querySelectorAll("[data-filter]").forEach((item) => {
        item.classList.toggle("active", item === filterButton);
      });
      renderExecutionDetails();
      return;
    }

    const tabButton = event.target.closest("[data-tab]");
    if (tabButton) {
      state.activeTab = tabButton.dataset.tab;
      document.querySelectorAll("[data-tab]").forEach((item) => {
        item.classList.toggle("active", item === tabButton);
      });
      document.querySelectorAll(".tab-view").forEach((view) => {
        view.classList.toggle("active", view.id === `${state.activeTab}View`);
      });
      return;
    }

    const copyButton = event.target.closest("#copyMockBtn");
    if (copyButton) {
      const mockBody = document.querySelector("#mockBody");
      if (!mockBody) return;
      navigator.clipboard.writeText(mockBody.textContent)
        .then(() => showToast("Mock 响应已复制"))
        .catch(() => showToast("当前浏览器不支持自动复制"));
    }
  });

  document.addEventListener("submit", (event) => {
    if (event.target.matches("#crudForm")) {
      event.preventDefault();
      submitCrudForm(event.target);
    }
  });

  document.addEventListener("change", (event) => {
    if (event.target.matches("#mockSelect")) {
      renderMockBody();
    }
  });

  el.runBtn.addEventListener("click", runSuite);
  el.resetBtn.addEventListener("click", resetRun);
}

bindEvents();
renderApp();
