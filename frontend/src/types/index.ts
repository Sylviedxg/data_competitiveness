export interface User {
  id: number
  username: string
  role: string
}

export interface Product {
  id: number
  name: string
  type: '己方' | '竞品'
  description: string
  evaluationGroupCount?: number
  createdAt: string
  updatedAt: string
}

export interface Dimension {
  id: number
  code: string
  name: string
  weight: number
  score?: number | null
}

export interface SubDimension {
  id: number
  dimensionId: number
  code: string
  name: string
  description: string
  weight: number
  sortOrder: number
}

export interface Indicator {
  id: number
  subDimensionId: number
  code: string
  name: string
  description: string
  direction: '正向' | '反向'
  weight: number
  measurementMethod: string
  owner: string
  sortOrder: number
}

export interface IndicatorBaseline {
  id: number
  indicatorId: number
  baselineValue: number
  sourceName: string
  sourceUrl: string
  updateCycle: '月度' | '季度' | '半年' | '年度'
  ceilingValue?: number
  dynamicBestValue?: number
  dynamicBestProductName?: string
  isDynamicBestActive?: boolean
  version: string
}

export type DataStatus = 'collected' | 'outdated' | 'unavailable' | 'pending'

export interface MeasuredValue {
  id: number
  evaluationGroupId: number
  productId: number
  indicatorId: number
  measuredValue: number | null
  dataStatus: DataStatus
  unavailableReason?: string
  collectedAt?: string
  collector: '手动' | 'Agent'
  note?: string
}

export interface EvaluationGroup {
  id: number
  name: string
  productIds: number[]
  baselineSnapshotId: string
  isDefault: boolean
  isArchived: boolean
  createdAt: string
}

export interface EntityType {
  id: number
  code: string
  name: string
  domain: string
  priority: 'P0' | 'P1' | 'P2' | 'P3' | 'P4'
  attributeCount?: number
  indicatorCount?: number
  version: number
}

export interface DataSource {
  id: number
  name: string
  url: string
  entityTypeName: string
  sourceType: '公开免费' | '商业付费' | '内部自建' | '合作共享'
  accessStatus: '已接入' | '待接入' | '不可获取'
  updateFrequency: string
  businessValueRating: number
  qualityRating: number
}

export interface AgentTask {
  id: number
  name: string
  entityTypeName: string
  attribute: string
  datasourceName: string
  agentType: '爬虫' | 'API' | 'OSINT解析' | '基线监控'
  frequency: string
  triggerMode: '手动' | '定时'
  status: '启用' | '停用'
  lastRunAt?: string
  lastStatus: '成功' | '失败' | '运行中' | null
}

export interface InterviewSession {
  id: number
  name: string
  interviewDate: string
}

export interface InterviewScore {
  id: number
  sessionId: number
  respondentName: string
  respondentRole: string
  d7_1: number
  d7_2: number
  d7_3: number
  d7_4: number
  d7_5: number
}

export interface DimensionScore {
  dimensionCode: string
  dimensionName: string
  weight: number
  scores: Record<string, number | null>
}

export interface HeatmapCell {
  product: string
  dimension: string
  score: number | null
}

export interface TrendPoint {
  date: string
  values: Record<string, number>
}

export interface DrillDownData {
  dimensionCode: string
  dimensionName: string
  dimensionScore: number
  dimensionWeight: number
  subDimensions: {
    code: string
    name: string
    weight: number
    indicators: {
      code: string
      name: string
      score: number | null
      measuredValue: number | null
      baselineValue: number
      baselineType: string
      isDynamicBest: boolean
      dataStatus: DataStatus
      entityName?: string
      datasourceName?: string
    }[]
  }[]
}

export interface IndicatorTreeNode {
  key: string
  label: string
  code: string
  type: 'dimension' | 'subDimension' | 'indicator'
  weight: number
  children?: IndicatorTreeNode[]
  data?: Indicator & { baseline?: IndicatorBaseline }
}
