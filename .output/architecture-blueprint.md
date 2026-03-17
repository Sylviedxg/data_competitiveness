# 数据竞争力评估平台 · 架构蓝图

> 版本：v1.1 | 日期：2026-03-14
> 变更：引入行业版本层，从军工专用工具升级为行业通用数据竞争力评估引擎

---

## 一、系统架构总览

### 1.1 三层架构模型

平台采用**消费层 / 通用引擎层 / 行业配置层**三层分离架构，核心引擎与行业配置解耦，支持多行业复用。

```
┌─────────────────────────────────────────────────────────────────┐
│                       消费层（所有页面）                          │
│  浏览器 → Vue 3 + TypeScript + Naive UI + Pinia + ECharts       │
│  所有行业版本共用同一套前端，通过行业版本选择器切换上下文         │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API (JSON) + JWT Token
┌────────────────────────────┼────────────────────────────────────┐
│                   通用引擎层（行业无关）                          │
│  FastAPI + PyCore                                                │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────────┐   │
│  │ 认证模块 │ │ 业务 API │ │ 计分引擎 │ │ Agent 调度引擎    │   │
│  │ JWT     │ │ CRUD     │ │ 得分聚合 │ │ 采集/处理/日志    │   │
│  │         │ │          │ │ 权重归一 │ │                   │   │
│  └─────────┘ └──────────┘ │ 基线裁决 │ └───────────────────┘   │
│                            │ 快照冻结 │                          │
│  ┌──────────────────────┐ └──────────┘ ┌───────────────────┐   │
│  │ 溯源引擎             │              │ 推演引擎           │   │
│  │ 指标→实体→数据源     │              │ What-if 模拟       │   │
│  └──────────────────────┘              └───────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                   行业配置层（按行业独立）                        │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐   │
│  │ 指标体系模板     │ │ 实体本体模板     │ │ 数据源台账模板   │   │
│  │ D1-D7 维度定义   │ │ 实体类型/属性    │ │ 数据源清单       │   │
│  │ 二三级指标       │ │ 实体关系         │ │ 映射规则         │   │
│  │ 权重/基线        │ │ 数据域定义       │ │ Agent 采集配置   │   │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘   │
│                                                                  │
│  行业版本实例：                                                   │
│  ├─ ✈️ 民航/海事版（MVP）：飞机/船舶/机场/港口/航空公司         │
│  ├─ 🏥 医疗数据版（V2+）：医院/药品/器械/临床试验               │
│  ├─ 💰 金融数据版（V2+）：公司/基金/行情/舆情                   │
│  └─ ...                                                          │
├─────────────────────────────────────────────────────────────────┤
│              SQLAlchemy (async) ORM                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────┴────────┐
                    │   SQLite 数据库  │
                    └─────────────────┘
```

### 1.2 层级边界定义

| 层 | 职责 | 行业相关性 | 变更频率 |
|----|------|-----------|---------|
| **消费层** | 页面渲染、图表展示、用户交互 | 行业无关，所有版本共用 | 低（功能迭代时） |
| **通用引擎层** | 计分引擎、溯源引擎、推演引擎、快照冻结、Agent 调度框架、认证 | 行业无关，纯算法/框架 | 极低（核心稳定） |
| **行业配置层** | 指标体系模板、实体本体模板、数据源台账模板、数据域定义、Agent 采集配置 | **行业强相关**，每个行业独立一套 | 高（新行业接入时） |

**关键设计原则**：
- 通用引擎层**不包含任何行业术语**（如"飞机""船舶"），只处理抽象的"实体类型""指标""数据源"
- 行业配置层通过**行业版本（IndustryProfile）**隔离，每个版本拥有独立的指标体系、实体本体、数据源台账
- 消费层通过**行业版本选择器**切换当前上下文，所有查询自动附加 `industry_profile_id` 过滤
- MVP 阶段仅实现民航/海事版，但数据模型预留行业版本外键

### 1.3 部署拓扑

```
本地开发机
├── 前端 Dev Server (Vite, port 5173)
├── 后端 API Server (Uvicorn, port 8000)
├── SQLite 文件 (data.db)
└── Cpolar 内网穿透 → 外部访问
```

---

## 二、前端架构

### 技术栈

| 职责 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 (Composition API) | 3.4+ |
| 语言 | TypeScript | 5.x |
| 状态管理 | Pinia | 2.x |
| 路由 | Vue Router | 4.x |
| UI 组件库 | Naive UI | 2.x |
| 图表 | ECharts | 5.x |
| HTTP 客户端 | Axios | 1.x |
| 构建工具 | Vite | 5.x |

### 目录结构

```
frontend/
├── src/
│   ├── api/              # API 调用层（按模块拆分）
│   │   ├── auth.ts
│   │   ├── dashboard.ts
│   │   ├── indicators.ts
│   │   ├── dataEntry.ts
│   │   ├── products.ts
│   │   ├── entities.ts
│   │   ├── datasources.ts
│   │   └── agents.ts
│   ├── assets/           # 静态资源（Logo SVG、字体）
│   ├── components/       # 通用组件
│   │   ├── layout/       # AppLayout, Sidebar, TopBar
│   │   ├── charts/       # RadarChart, HeatMap, TrendLine
│   │   ├── table/        # DataTable, MatrixTable
│   │   └── common/       # StatusBadge, ScoreCell, BaselineTag
│   ├── composables/      # 组合式函数
│   │   ├── useAuth.ts
│   │   ├── useScoreCalc.ts
│   │   └── useTheme.ts
│   ├── router/           # 路由配置 + 守卫
│   │   └── index.ts
│   ├── stores/           # Pinia stores
│   │   ├── auth.ts
│   │   ├── dashboard.ts
│   │   ├── indicators.ts
│   │   └── evaluation.ts
│   ├── types/            # TypeScript 类型定义
│   │   └── index.ts
│   ├── utils/            # 工具函数
│   │   ├── http.ts       # Axios 实例 + 拦截器
│   │   ├── score.ts      # 前端得分计算（推演用）
│   │   └── format.ts     # 格式化工具
│   ├── views/            # 页面组件（与路由 1:1）
│   │   ├── LoginView.vue
│   │   ├── DashboardView.vue
│   │   ├── SimulationView.vue
│   │   ├── DataEntryView.vue
│   │   ├── AgentCenterView.vue
│   │   ├── IndicatorsView.vue
│   │   ├── EntitiesView.vue
│   │   ├── DatasourcesView.vue
│   │   └── SettingsProductsView.vue
│   ├── App.vue
│   └── main.ts
├── public/
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

### 路由表

| 路由 | 组件 | 守卫 | 布局 |
|------|------|------|------|
| `/login` | LoginView | 未登录可访问 | 全屏 |
| `/dashboard` | DashboardView | requireAuth | AppLayout |
| `/simulation` | SimulationView | requireAuth | AppLayout |
| `/data-entry` | DataEntryView | requireAuth | AppLayout |
| `/agent-center` | AgentCenterView | requireAuth | AppLayout |
| `/indicators` | IndicatorsView | requireAuth | AppLayout |
| `/entities` | EntitiesView | requireAuth | AppLayout |
| `/datasources` | DatasourcesView | requireAuth | AppLayout |
| `/settings/products` | SettingsProductsView | requireAuth | AppLayout |

### 状态管理

```
Pinia Stores
├── auth          # token, user info, login/logout
├── dashboard     # 当前评估组, 综合指数, 雷达图数据, 得分表
├── indicators    # 指标树, 选中指标, 基线配置
├── evaluation    # 评估组列表, 产品列表
└── dataEntry     # 实测值矩阵, D7 打分数据
```

---

## 三、后端架构

### 技术栈

| 职责 | 技术 | 版本 |
|------|------|------|
| Web 框架 | FastAPI | 0.110+ |
| 应用框架 | PyCore | latest |
| ORM | SQLAlchemy (async) | 2.x |
| 数据库 | SQLite + aiosqlite | — |
| 认证 | python-jose (JWT) | — |
| 密码 | bcrypt (passlib) | — |
| HTTP 客户端 | httpx | — |
| HTML 解析 | BeautifulSoup4 | — |
| LLM 调用 | openai SDK | — |

### 目录结构

```
backend/
├── app/
│   ├── api/              # API 路由层
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── dashboard.py
│   │   │   ├── indicators.py
│   │   │   ├── data_entry.py
│   │   │   ├── products.py
│   │   │   ├── evaluation_groups.py
│   │   │   ├── entities.py
│   │   │   ├── datasources.py
│   │   │   └── agents.py
│   │   └── deps.py       # 依赖注入（当前用户、DB Session）
│   ├── core/             # 核心配置
│   │   ├── config.py     # 环境变量、数据库路径
│   │   ├── security.py   # JWT 生成/验证、密码哈希
│   │   └── database.py   # async engine + session
│   ├── models/           # SQLAlchemy ORM 模型
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── indicator.py  # Dimension, SubDimension, Indicator
│   │   ├── baseline.py
│   │   ├── evaluation.py
│   │   ├── measured_value.py
│   │   ├── entity.py
│   │   ├── datasource.py
│   │   ├── interview.py
│   │   ├── agent.py
│   │   └── changelog.py
│   ├── schemas/          # Pydantic 请求/响应模型
│   │   └── (与 models 对应)
│   ├── services/         # 业务逻辑层
│   │   ├── score_engine.py    # 得分计算引擎（核心）
│   │   ├── baseline_service.py
│   │   ├── indicator_service.py
│   │   └── data_entry_service.py
│   ├── agents/           # Agent 采集体系
│   │   ├── base.py       # BaseAgent 抽象类
│   │   ├── api_agent.py  # API 采集 Agent
│   │   ├── scraper_agent.py  # 爬虫采集 Agent
│   │   ├── osint_agent.py    # OSINT 解析 Agent（LLM）
│   │   ├── scheduler.py      # 调度器（手动触发 + 定时配置）
│   │   └── mapping.py        # 数据映射规则执行
│   └── main.py           # FastAPI 应用入口
├── migrations/           # 数据库迁移（Alembic，可选）
├── tests/
├── requirements.txt
└── pyproject.toml
```

### API 设计规范

- 基础路径：`/api/v1/`
- 认证：`Authorization: Bearer <JWT Token>`
- 响应格式：`{ "code": 0, "data": {...}, "message": "ok" }`
- 错误格式：`{ "code": 40001, "data": null, "message": "xxx" }`
- 分页：`?page=1&page_size=20` → `{ "items": [], "total": 100, "page": 1 }`

### 核心 API 概览

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 认证 | POST | `/auth/login` | 登录，返回 JWT |
| 认证 | GET | `/auth/me` | 当前用户信息 |
| 指标 | GET | `/indicators/tree` | 完整指标树（含权重） |
| 指标 | PUT | `/indicators/{id}` | 更新指标配置 |
| 基线 | PUT | `/indicators/{id}/baseline` | 更新基线，自动生成版本快照 |
| 产品 | GET/POST | `/products` | 产品 CRUD |
| 评估组 | GET/POST | `/evaluation-groups` | 评估组 CRUD |
| 大盘 | GET | `/dashboard/overview` | 综合指数+雷达图+得分表 |
| 大盘 | GET | `/dashboard/heatmap` | 热力图数据 |
| 大盘 | GET | `/dashboard/trend` | 趋势图数据 |
| 大盘 | GET | `/dashboard/drill-down/{dim_id}` | 指标下钻明细 |
| 录入 | GET | `/data-entry/matrix` | 实测值矩阵 |
| 录入 | PUT | `/data-entry/values/{id}` | 更新单个实测值 |
| 录入 | POST | `/data-entry/import` | 批量导入 |
| D7 | GET/POST | `/d7/sessions` | 期次管理 |
| D7 | POST | `/d7/sessions/{id}/scores` | 录入打分 |
| 实体 | GET/POST | `/entities` | 实体类型 CRUD |
| 数据源 | GET/POST | `/datasources` | 数据源 CRUD |
| Agent | GET/POST | `/agents/tasks` | 采集任务 CRUD |
| Agent | POST | `/agents/tasks/{id}/run` | 手动触发 |
| Agent | GET | `/agents/tasks/{id}/logs` | 采集日志 |

---

## 四、得分计算引擎

核心模块 `score_engine.py`，负责全链路得分计算。

### 计算流程

```
输入：evaluation_group_id, product_id
│
├─ 1. 加载该评估组下该产品的所有实测值
├─ 2. 遍历每个三级指标
│   ├─ 检查数据状态
│   │   ├─ pending → 跳过
│   │   ├─ unavailable → 标记剔除
│   │   ├─ outdated → 使用历史值
│   │   └─ collected → 正常计算
│   ├─ 获取基线值
│   │   ├─ 竞品动态最优 > 行业标准？→ 使用动态最优 + ⚡
│   │   └─ 否 → 使用行业标准
│   └─ 计算得分
│       ├─ 正向：MIN(实测值/基线值, 1) × 100
│       └─ 反向：MAX((1-实测值/基线值), 0) × 100
│
├─ 3. 二级维度得分 = Σ(三级得分 × 归一化后三级权重)
├─ 4. 一级维度得分 = Σ(二级得分 × 归一化后二级权重)
├─ 5. 综合指数 = Σ(一级得分 × 一级权重)
│       D1(15%) + D2(20%) + D3(25%) + D4(15%)
│       + D5(10%) + D6(5%) + D7(10%) = 100%
│
│   注：若某一级维度全部待填 → 得分显示"—"，
│       不参与综合指数计算，权重也不归一给其他维度
│
└─ 输出：三级得分[], 二级得分[], 一级得分[], 综合指数
```

### 权重归一化

当同层级存在"不可获取"指标时，剔除其权重后对剩余指标归一化：

```python
def normalize_weights(indicators: list[dict]) -> list[dict]:
    active = [i for i in indicators if i["status"] != "unavailable"]
    total = sum(i["weight"] for i in active)
    if total == 0:
        return active
    for i in active:
        i["normalized_weight"] = i["weight"] / total
    return active
```

---

## 五、Agent 采集体系

### 分层架构

```
┌────────────────────────────────────────────┐
│              Agent 调度引擎                 │
│  手动触发 / 定时调度(配置项) / 状态管理    │
├────────────────────────────────────────────┤
│                                            │
│  ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │ API Agent│ │爬虫 Agent│ │OSINT Agent │ │  ← 采集层
│  │ httpx    │ │httpx+BS4 │ │httpx+LLM   │ │
│  └────┬─────┘ └────┬─────┘ └─────┬──────┘ │
│       │            │              │         │
│  ┌────┴────────────┴──────────────┴──────┐ │
│  │         数据映射规则引擎               │ │  ← 处理层(简化)
│  │  原始值 → 映射规则 → 指标实测值       │ │
│  └─────────────────┬─────────────────────┘ │
│                    │                        │
│  ┌─────────────────┴─────────────────────┐ │
│  │        写回 + 得分重算触发             │ │
│  │  → measured_values 表                  │ │
│  │  → score_engine.recalculate()         │ │
│  └───────────────────────────────────────┘ │
└────────────────────────────────────────────┘
```

### Agent 基类

```python
class BaseAgent:
    task: AgentTask

    async def collect(self) -> dict:
        """执行采集，返回原始结果"""
        raise NotImplementedError

    async def run(self):
        log = AgentLog(task_id=self.task.id, run_at=now())
        try:
            raw = await self.collect()
            log.raw_result = raw
            mapped = await self.apply_mapping(raw)
            log.processed_value = mapped
            await self.write_back(mapped)
            log.status = "成功"
        except Exception as e:
            log.status = "失败"
            log.error_message = str(e)
        finally:
            await save(log)
```

### MVP Agent 实例

| Agent | 类型 | 数据源 | 目标 |
|-------|------|--------|------|
| SpaceTrack Agent | API | SpaceTrack REST API | 卫星.跟踪目标数量 → D1-3-1 |
| FR24 Agent | 爬虫 | FlightRadar24 页面 | 军机.日跟踪数量 → D1-1-1 |
| OSINT Agent | OSINT | 新闻/社媒 | 事件.结构化提取 → D3 相关指标 |

---

## 六、数据库设计

### ER 关系图

```
                          industry_profiles (行业版本)
                                │
                ┌───────────────┼───────────────────────────────┐
                │               │                               │
                ▼               ▼                               ▼
users      dimensions     entity_types                    datasources
           (行业配置层)   (行业配置层)                    (行业配置层)
                │               │                               │
                ▼               ├── entity_attributes            │
          sub_dimensions        ├── entity_relations             │
                │               │                               │
                ▼               │                               │
          indicators ◄──── entity_indicator_map                 │
                │          datasource_indicator_map ◄───────────┘
                │
                ├── indicator_baselines (版本快照)
                │
products ◄── evaluation_group_products ──► evaluation_groups
    │                                           │
    ▼                                           ▼
measured_values ◄───────────────────── indicator_id
    │
    └── agent_logs ◄── agent_tasks ──► data_mapping_rules

interview_sessions ──► interview_scores

change_logs (通用变更日志)
```

### 行业版本层新增表

| # | 表名 | 说明 | 关键字段 |
|---|------|------|---------|
| 0 | **industry_profiles** | 行业版本 | code, name, description, is_active, is_default |

**industry_profiles 表结构**：

```
IndustryProfile {
  id: int (PK)
  code: string (唯一编码，如 MILITARY, MEDICAL, FINANCE)
  name: string (显示名称，如 "军工情报版")
  description: text (行业版本说明)
  is_active: boolean (是否启用)
  is_default: boolean (是否为当前默认版本)
  created_at: datetime
  updated_at: datetime
}
```

**行业版本外键扩展**：以下配置层表新增 `industry_profile_id` 外键，实现行业隔离：

| 表 | 新增字段 | 说明 |
|----|---------|------|
| dimensions | industry_profile_id (FK) | 每个行业版本独立的一级维度 |
| sub_dimensions | （通过 dimension 间接关联） | 自动继承 |
| indicators | （通过 sub_dimension 间接关联） | 自动继承 |
| indicator_baselines | （通过 indicator 间接关联） | 自动继承 |
| entity_types | industry_profile_id (FK) | 每个行业版本独立的实体本体 |
| datasources | industry_profile_id (FK) | 每个行业版本独立的数据源台账 |
| agent_tasks | industry_profile_id (FK) | 采集任务归属行业版本 |
| evaluation_groups | industry_profile_id (FK) | 评估组归属行业版本 |
| products | industry_profile_id (FK) | 产品归属行业版本 |

**通用引擎层表（行业无关，无 industry_profile_id）**：

| 表 | 说明 |
|----|------|
| users | 用户账号，跨行业版本共用 |
| measured_values | 实测值（通过 indicator_id 间接关联行业版本） |
| measured_value_history | 实测值历史 |
| interview_sessions / interview_scores | D7 打分（通过 evaluation_group 间接关联） |
| agent_logs | 采集日志（通过 agent_task 间接关联） |
| data_mapping_rules | 映射规则（通过 agent_task 间接关联） |
| change_logs | 变更日志（通用） |

### 核心表清单（23 张）

| # | 表名 | 说明 | 关键字段 | 层 |
|---|------|------|---------|-----|
| 1 | **industry_profiles** | **行业版本** | **code, name, is_active, is_default** | **行业配置** |
| 2 | users | 用户 | username, password_hash, role | 通用引擎 |
| 3 | products | 产品 | name, type(己方/竞品), **industry_profile_id(FK)** | 行业配置 |
| 4 | dimensions | 一级维度 | code(D1-D7), name, weight, **industry_profile_id(FK)** | 行业配置 |
| 5 | sub_dimensions | 二级维度 | dimension_id(FK), code, name, weight | 行业配置 |
| 6 | indicators | 三级指标 | sub_dimension_id(FK), code, name, direction, weight, owner | 行业配置 |
| 7 | indicator_baselines | 基线配置 | indicator_id(FK), baseline_value, source, version | 行业配置 |
| 8 | evaluation_groups | 评估组 | name, baseline_snapshot_id, is_default, **industry_profile_id(FK)** | 行业配置 |
| 9 | evaluation_group_products | 评估组-产品关联 | group_id(FK), product_id(FK) | 通用引擎 |
| 10 | measured_values | 实测值 | group_id(FK), product_id(FK), indicator_id(FK), value, status | 通用引擎 |
| 11 | measured_value_history | 实测值历史 | measured_value_id(FK), old_value, new_value | 通用引擎 |
| 12 | entity_types | 实体类型 | code, name, domain, priority, **industry_profile_id(FK)** | 行业配置 |
| 13 | entity_attributes | 实体属性 | entity_type_id(FK), name, data_type, category | 行业配置 |
| 14 | entity_relations | 实体关系 | source_id(FK), target_id(FK), relation_name | 行业配置 |
| 15 | entity_indicator_map | 实体-指标映射 | entity_type_id(FK), indicator_id(FK) | 行业配置 |
| 16 | datasources | 数据源 | name, url, entity_type_id(FK), source_type, **industry_profile_id(FK)** | 行业配置 |
| 17 | datasource_indicator_map | 数据源-指标映射 | datasource_id(FK), indicator_id(FK) | 行业配置 |
| 18 | interview_sessions | D7 访谈期次 | name, interview_date | 通用引擎 |
| 19 | interview_scores | D7 打分记录 | session_id(FK), respondent, d7_1~d7_5 | 通用引擎 |
| 20 | agent_tasks | 采集任务 | name, agent_type, trigger_mode, **industry_profile_id(FK)** | 行业配置 |
| 21 | data_mapping_rules | 映射规则 | task_id(FK), source_field, target_indicator_id(FK) | 通用引擎 |
| 22 | agent_logs | 采集日志 | task_id(FK), status, raw_result, error | 通用引擎 |
| 23 | change_logs | 变更日志 | entity_type, entity_id, action, diff, operator | 通用引擎 |

### 预置数据

系统初始化时自动插入：

| 数据 | 内容 |
|------|------|
| 行业版本 | 军工情报版（code=MILITARY, is_default=true） |
| 管理员 | admin 账号，初始密码系统生成 |
| 一级维度 | D1-D7（编号、名称、权重，归属军工情报版） |
| 产品 | 旌旗（己方，不可删除，归属军工情报版） |
| 6 个数据域 | AVIATION, MARITIME, SATELLITE, ELECTROMAGNETIC, OSINT, KNOWLEDGE_GRAPH |
| P0 实体类型 | 军机、军舰、雷达、部队、国家（归属军工情报版） |

### 行业版本接入流程（V2+）

```
1. 创建 IndustryProfile 记录（如 code=MEDICAL, name="医疗数据版"）
2. 导入行业指标体系模板 → 生成该版本下的 dimensions / sub_dimensions / indicators
3. 导入行业实体本体模板 → 生成该版本下的 entity_types / entity_attributes
4. 配置数据源台账 → 绑定该版本下的 datasources
5. 配置 Agent 采集任务 → 绑定该版本下的 agent_tasks
6. 创建产品和评估组 → 开始评估
```

---

## 七、安全与性能

### 安全策略

| 措施 | 实现 |
|------|------|
| 认证 | JWT Token，24h 过期，Bearer 方式传递 |
| 密码存储 | bcrypt 哈希，不存明文 |
| 登录保护 | 连续 5 次失败锁定 15 分钟 |
| API 权限 | MVP 阶段仅校验 Token 有效性，不做角色权限 |
| CORS | 仅允许前端域名 |
| 网络客户端 | httpx/openai 不继承环境变量 |

### 性能目标

| 指标 | 目标 |
|------|------|
| 大盘页加载 | < 2s |
| 得分重算 | < 500ms |
| API 响应（普通 CRUD） | < 200ms |
| 并发用户 | ~20 人（SQLite 读多写少） |
| 数据库文件大小 | < 100MB（MVP 阶段） |
