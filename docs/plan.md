# 开发计划

## 一、前端开发

### 开发顺序说明

按**功能依赖链**排序，确保每完成一个页面用户即可独立测试：

```
登录 → 产品与评估组 → 指标体系 → 实体本体 → 数据源台账
  → 数据录入 → 竞争力大盘(含下钻) → 模拟推演 → Agent 采集中心
```

### 基础设施
- [x] 项目初始化（Vue 3 + TypeScript + Naive UI + Pinia + Vue Router + ECharts）
- [x] 全局样式（深色主题、字体、色值变量）
- [x] 路由配置（含守卫）
- [x] 布局组件（AppLayout + SidebarNav 64px 图标导航）
- [x] Axios 封装 + Mock 数据层
- [x] TypeScript 类型定义
- [x] Pinia stores 骨架

### 页面清单

#### 第 1 步：登录页
- [x] 开发完成

#### 第 2 步：产品与评估组管理
- [x] 基础表格完成
- [x] 新建产品弹窗（Modal，含名称/类型单选/简介字段）
- [x] 新建评估组弹窗（Modal，含名称/产品多选/基线版本只读）
- [x] 编辑/删除交互（含 Popconfirm 确认）

#### 第 3 步：指标体系管理
- [x] 基础树+详情面板完成
- [x] 维度级别详情视图（选中一级维度时右侧展示二级维度卡片+指标列表）
- [x] 权重不合规警告条
- [x] 新建二级维度弹窗（名称/编号/权重/说明）
- [x] 新建三级指标弹窗（名称/编号/所属二级维度/权重/度量方式/方向/说明/负责人）
- [x] 指标变更历史弹窗（时间线展示）

#### 第 4 步：实体本体管理
- [x] 基础列表完成
- [x] 实体详情页（概览 Tab）
- [x] 关系 Tab（关联实体卡片，含名称+实例数量）
- [x] 指标映射 Tab（表格：指标编号/名称/度量方式/权重）
- [x] 新建实体类型弹窗（名称/说明/预设属性标签）

#### 第 5 步：数据源台账
- [x] 基础列表+矩阵视图完成
- [x] 数据源详情 Drawer（类型/状态/URL/采集时间/成功率/关联指标）
- [x] 新增数据源弹窗（名称/类型/Base URL）

#### 第 6 步：数据录入中心
- [x] 基础矩阵+D7 打分完成
- [x] 单元格内联编辑状态（双击编辑+确认/取消按钮）
- [x] 新建访谈期次弹窗（名称/开始日期/结束日期/参评产品多选）
- [x] Mock 数据中的姓名已更新为"陈磊/苏涵/林博"

#### 第 7 步：竞争力大盘（含指标下钻 Drawer）
- [x] 基础大盘+Drawer 完成
- [x] 热力图改为产品×维度矩阵（3行×7列）
- [x] Mock 数据与 PRD 对齐
- [x] Drawer 新增竞品维度得分对比条（颜色与热力图一致）
- [x] 评估组选择器展开下拉菜单（含评估组列表+管理入口）
- [x] 空状态（无评估组时引导卡片）

#### 第 8 步：模拟推演
- [x] 页面创建（SimulationPage.vue）
- [x] 基准评估组选择
- [x] 指标调整面板（按维度分组 Collapse + Slider + InputNumber）
- [x] 实时预览得分变化（综合指数 + 各维度）
- [x] 雷达图叠加对比（虚线 vs 实线）
- [x] 提分 ROI 排序表 Top 10
- [x] 保存推演快照弹窗

#### 第 9 步：Agent 采集中心
- [x] 页面创建（AgentCenterPage.vue）
- [x] 统计卡片×4（总任务/运行中/成功/失败）
- [x] 采集任务列表（含 Agent 类型徽章、筛选）
- [x] 手动触发执行
- [x] 新建采集任务弹窗（任务名/Agent类型/实体/数据源/URL）
- [x] 日志详情 Drawer（采集统计+日志控制台）
- [x] 保存推演方案弹窗

### 前端验收
- [x] 用户验收通过

## 二、后端开发

### 基础设施
- [x] requirements.txt
- [x] .env / .env.example / config.py
- [x] db/session.py（async engine + session）
- [x] db/models.py（24 张 ORM 表）
- [x] db/seed.py（预置数据：行业版本、admin、D1-D7、旌旗、P0 实体）
- [x] main.py（PyCore APIServer + lifespan）
- [x] api/deps.py（get_db, get_current_user）
- [x] 用户安装依赖并启动验证

### 功能 1：用户认证（无依赖）
- [x] services/auth.py（密码验证、JWT 生成/解析）
- [x] api/routes/auth.py（POST /login, GET /me）
- [x] 前端对接 LoginPage.vue
- [x] 用户测试通过（修复：JWT sub 需为 string；前端 baseURL 去重前缀）

### 功能 2：产品管理（依赖 F1）
- [x] repositories/product.py
- [x] api/routes/products.py（CRUD）
- [x] 前端对接 SettingsProductsPage 产品 Tab
- [x] 用户测试通过

### 功能 3：指标体系（依赖 F1）
- [x] repositories/indicator.py
- [x] api/routes/indicators.py（tree/新建/更新/基线/变更历史）
- [x] 前端对接 IndicatorsPage
- [x] 用户测试通过（修复：创建写入changelog、新增二级维度/指标编辑、全局变更历史）

### 功能 4：评估组管理（依赖 F2 + F3）
- [x] repositories/evaluation_group.py
- [x] api/routes/evaluation_groups.py（CRUD + archive）
- [x] 前端对接 SettingsProductsPage 评估组 Tab
- [x] 用户测试通过（修复：create/update 后 selectinload products 避免 MissingGreenlet）

### 功能 5：实体本体（依赖 F3）
- [x] repositories/entity.py
- [x] api/routes/entities.py（列表/详情含属性+关系+指标映射）
- [x] 前端对接 EntitiesPage
- [x] 用户测试通过（修复：新建弹窗加数据域/优先级、完善飞机船舶属性、补充指标映射、修复关系Tab渲染）

### 功能 6：数据源台账（依赖 F3 + F5）
- [x] repositories/datasource.py
- [x] api/routes/datasources.py（列表/详情/创建）
- [x] 前端对接 DatasourcesPage
- [x] 用户测试通过（修复：创建弹窗补齐对应实体/更新频率/业务价值/质量评级字段）

### 功能 7：数据录入 + D7 打分（依赖 F3 + F4）
- [x] repositories/data_entry.py
- [x] api/routes/data_entry.py（矩阵/更新）
- [x] api/routes/d7.py（期次/打分）
- [x] 前端对接 DataEntryPage
- [x] 用户测试通过（优化：矩阵展示方向/基线/单元格得分，新增一键重算得分按钮）

### 功能 8：得分计算引擎（依赖 F7）
- [x] services/score_engine.py（核心计分逻辑）
- [x] api/routes/scores.py（重算触发）
- [x] 用户测试通过（验证：按基线+实测值公式计算各级得分，并驱动大盘/趋势）

### 功能 9：竞争力大盘（依赖 F8）
- [x] api/routes/dashboard.py（overview/heatmap/trend/drill-down）
- [x] 前端对接 DashboardPage
- [x] 用户测试通过（验证：综合指数、热力图、维度下钻与得分联动）

### 功能 10：模拟推演 + Agent 采集（依赖 F8 + F6）
- [x] api/routes/simulation.py（快照保存/列表）
- [x] api/routes/agents.py（任务 CRUD/触发/日志 + AI 评估 Mock）
- [x] 前端对接 SimulationPage + AgentCenterPage
- [ ] 用户测试通过
