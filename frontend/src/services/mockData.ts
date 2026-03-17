import type {
  Product, Dimension, DimensionScore, HeatmapCell,
  TrendPoint, DrillDownData, EntityType, DataSource,
  AgentTask, InterviewScore, InterviewSession, EvaluationGroup,
  IndicatorTreeNode,
} from '../types'

export const mockProducts: Product[] = [
  { id: 1, name: '旌旗', type: '己方', description: '己方数据情报产品', evaluationGroupCount: 3, createdAt: '2025-06-01', updatedAt: '2026-03-14' },
  { id: 2, name: 'FlightAware', type: '竞品', description: '全球航空数据平台', evaluationGroupCount: 2, createdAt: '2025-08-01', updatedAt: '2026-03-14' },
  { id: 3, name: 'RadarBox', type: '竞品', description: '航空追踪数据竞品', evaluationGroupCount: 2, createdAt: '2025-07-01', updatedAt: '2026-03-14' },
  { id: 4, name: 'Kpler/MT', type: '竞品', description: '海事大数据平台', evaluationGroupCount: 1, createdAt: '2026-02-20', updatedAt: '2026-03-14' },
]

export const mockDimensions: Dimension[] = [
  { id: 1, code: 'D1', name: '覆盖广度', weight: 0.15 },
  { id: 2, code: 'D2', name: '信息深度', weight: 0.20 },
  { id: 3, code: 'D3', name: '数据时效', weight: 0.25 },
  { id: 4, code: 'D4', name: '数据准确性', weight: 0.15 },
  { id: 5, code: 'D5', name: '数据一致性', weight: 0.10 },
  { id: 6, code: 'D6', name: '数据可信度', weight: 0.05 },
  { id: 7, code: 'D7', name: '用户感知', weight: 0.10 },
]

export const mockEvaluationGroups: EvaluationGroup[] = [
  { id: 1, name: '2026-Q1 季度评估', productIds: [1, 2, 3], baselineSnapshotId: 'BL-2026-01-001', isDefault: true, isArchived: false, createdAt: '2026-01-15' },
  { id: 2, name: '2025-Q4 季度评估', productIds: [1, 2], baselineSnapshotId: 'BL-2025-10-003', isDefault: false, isArchived: false, createdAt: '2025-10-01' },
  { id: 3, name: 'Kpler 专项对比', productIds: [1, 4], baselineSnapshotId: 'BL-2026-01-001', isDefault: false, isArchived: false, createdAt: '2026-02-20' },
]

export const mockDimensionScores: DimensionScore[] = [
  { dimensionCode: 'D1', dimensionName: '覆盖广度', weight: 0.15, scores: { '旌旗': 62.3, 'FlightAware': 88.5, 'RadarBox': 72.0 } },
  { dimensionCode: 'D2', dimensionName: '信息深度', weight: 0.20, scores: { '旌旗': 72.8, 'FlightAware': 85.2, 'RadarBox': 68.5 } },
  { dimensionCode: 'D3', dimensionName: '数据时效', weight: 0.25, scores: { '旌旗': 78.0, 'FlightAware': 82.5, 'RadarBox': 65.0 } },
  { dimensionCode: 'D4', dimensionName: '数据准确性', weight: 0.15, scores: { '旌旗': 70.5, 'FlightAware': 75.0, 'RadarBox': 68.0 } },
  { dimensionCode: 'D5', dimensionName: '数据一致性', weight: 0.10, scores: { '旌旗': 65.0, 'FlightAware': 72.0, 'RadarBox': 58.0 } },
  { dimensionCode: 'D6', dimensionName: '数据可信度', weight: 0.05, scores: { '旌旗': 75.0, 'FlightAware': 80.0, 'RadarBox': 62.0 } },
  { dimensionCode: 'D7', dimensionName: '用户感知', weight: 0.10, scores: { '旌旗': 68.3, 'FlightAware': null, 'RadarBox': null } },
]

export const mockHeatmap: HeatmapCell[] = [
  { product: '旌旗', dimension: 'D1', score: 62 }, { product: '旌旗', dimension: 'D2', score: 73 },
  { product: '旌旗', dimension: 'D3', score: 78 }, { product: '旌旗', dimension: 'D4', score: 71 },
  { product: '旌旗', dimension: 'D5', score: 65 }, { product: '旌旗', dimension: 'D6', score: 75 },
  { product: '旌旗', dimension: 'D7', score: 68 },
  { product: 'FA', dimension: 'D1', score: 89 }, { product: 'FA', dimension: 'D2', score: 85 },
  { product: 'FA', dimension: 'D3', score: 83 }, { product: 'FA', dimension: 'D4', score: 75 },
  { product: 'FA', dimension: 'D5', score: 72 }, { product: 'FA', dimension: 'D6', score: 80 },
  { product: 'FA', dimension: 'D7', score: null },
  { product: 'RB', dimension: 'D1', score: 72 }, { product: 'RB', dimension: 'D2', score: 69 },
  { product: 'RB', dimension: 'D3', score: 65 }, { product: 'RB', dimension: 'D4', score: 68 },
  { product: 'RB', dimension: 'D5', score: 58 }, { product: 'RB', dimension: 'D6', score: 62 },
  { product: 'RB', dimension: 'D7', score: null },
]

export const mockTrend: TrendPoint[] = [
  { date: '2025-10', values: { '旌旗': 65.2, 'FlightAware': 71.0, 'RadarBox': 52.0 } },
  { date: '2025-11', values: { '旌旗': 67.0, 'FlightAware': 72.5, 'RadarBox': 53.5 } },
  { date: '2025-12', values: { '旌旗': 68.5, 'FlightAware': 73.0, 'RadarBox': 54.0 } },
  { date: '2026-01', values: { '旌旗': 69.1, 'FlightAware': 73.2, 'RadarBox': 54.5 } },
  { date: '2026-02', values: { '旌旗': 70.8, 'FlightAware': 74.0, 'RadarBox': 55.0 } },
  { date: '2026-03', values: { '旌旗': 72.3, 'FlightAware': 74.5, 'RadarBox': 55.5 } },
]

export const mockDrillDown: DrillDownData = {
  dimensionCode: 'D1',
  dimensionName: '覆盖广度',
  dimensionScore: 62.3,
  dimensionWeight: 0.15,
  subDimensions: [
    {
      code: 'D1-1', name: '航空域覆盖', weight: 0.5,
      indicators: [
        { code: 'D1-1-1', name: '日跟踪飞机架次', score: 71.0, measuredValue: 142000, baselineValue: 200000, baselineType: '行业标准', isDynamicBest: false, dataStatus: 'collected', entityName: '飞机', datasourceName: 'FlightRadar24' },
        { code: 'D1-1-2', name: 'ADS-B地面站接入数', score: 45.0, measuredValue: 18000, baselineValue: 40000, baselineType: '竞品动态最优', isDynamicBest: true, dataStatus: 'collected', entityName: '飞机', datasourceName: 'FlightRadar24' },
        { code: 'D1-1-3', name: '数据源接入数量', score: null, measuredValue: null, baselineValue: 8, baselineType: '行业标准', isDynamicBest: false, dataStatus: 'pending' },
      ],
    },
    {
      code: 'D1-2', name: '海事域覆盖', weight: 0.5,
      indicators: [
        { code: 'D1-2-1', name: '日跟踪船只数量', score: 78.0, measuredValue: 78000, baselineValue: 100000, baselineType: '理论天花板', isDynamicBest: false, dataStatus: 'outdated', entityName: '船舶', datasourceName: 'MarineTraffic' },
        { code: 'D1-2-2', name: '地理覆盖范围', score: 65.0, measuredValue: 65, baselineValue: 100, baselineType: '行业标准', isDynamicBest: false, dataStatus: 'collected', entityName: '船舶', datasourceName: 'Kpler' },
      ],
    },
  ],
}

export const mockEntityTypes: EntityType[] = [
  { id: 1, code: 'ENT-001', name: '飞机', domain: '航空域', priority: 'P0', attributeCount: 18, indicatorCount: 6, version: 3 },
  { id: 2, code: 'ENT-002', name: '船舶', domain: '海事域', priority: 'P0', attributeCount: 15, indicatorCount: 5, version: 2 },
  { id: 3, code: 'ENT-003', name: '机场', domain: '航空域', priority: 'P0', attributeCount: 12, indicatorCount: 4, version: 1 },
  { id: 4, code: 'ENT-004', name: '港口', domain: '海事域', priority: 'P0', attributeCount: 8, indicatorCount: 3, version: 1 },
  { id: 5, code: 'ENT-005', name: '航空公司', domain: '航空域', priority: 'P0', attributeCount: 10, indicatorCount: 2, version: 2 },
]

export const mockDataSources: DataSource[] = [
  { id: 1, name: 'FlightRadar24', url: 'https://flightradar24.com', entityTypeName: '航班', sourceType: '公开免费', accessStatus: '已接入', updateFrequency: '实时', businessValueRating: 4, qualityRating: 4 },
  { id: 2, name: 'FlightAware', url: 'https://flightaware.com', entityTypeName: '航班', sourceType: '商业付费', accessStatus: '已接入', updateFrequency: '实时', businessValueRating: 5, qualityRating: 5 },
  { id: 3, name: 'MarineTraffic', url: 'https://marinetraffic.com', entityTypeName: '船舶', sourceType: '公开免费', accessStatus: '已接入', updateFrequency: '实时', businessValueRating: 4, qualityRating: 3 },
  { id: 4, name: 'Kpler', url: 'https://kpler.com', entityTypeName: '船舶', sourceType: '商业付费', accessStatus: '待接入', updateFrequency: '日更', businessValueRating: 5, qualityRating: 4 },
]

export const mockAgentTasks: AgentTask[] = [
  { id: 1, name: 'FR24航班跟踪', entityTypeName: '航班', attribute: '日跟踪架次', datasourceName: 'FlightRadar24', agentType: '爬虫', frequency: '日更', triggerMode: '手动', status: '启用', lastRunAt: '2026-03-14 06:30', lastStatus: '成功' },
  { id: 2, name: 'MT船舶跟踪', entityTypeName: '船舶', attribute: '日跟踪船只数', datasourceName: 'MarineTraffic AIS', agentType: 'API', frequency: '日更', triggerMode: '定时', status: '启用', lastRunAt: '2026-03-14 08:00', lastStatus: '成功' },
  { id: 3, name: 'AIS数据源监控', entityTypeName: '船舶', attribute: 'AIS接收站数', datasourceName: 'Kpler/MT', agentType: 'API', frequency: '周更', triggerMode: '手动', status: '启用', lastRunAt: '2026-03-13 15:20', lastStatus: '失败' },
]

export const mockInterviewSessions: InterviewSession[] = [
  { id: 1, name: '2026-Q1', interviewDate: '2026-03-01' },
  { id: 2, name: '2025-Q4', interviewDate: '2025-12-15' },
  { id: 3, name: '2025-Q3', interviewDate: '2025-09-20' },
]

export const mockInterviewScores: Record<number, InterviewScore[]> = {
  1: [
    { id: 1, sessionId: 1, respondentName: '陈磊', respondentRole: 'PM', d7_1: 4, d7_2: 2, d7_3: 4, d7_4: 3, d7_5: 4 },
    { id: 2, sessionId: 1, respondentName: '苏涵', respondentRole: 'RD', d7_1: 3, d7_2: 3, d7_3: 3, d7_4: 4, d7_5: 3 },
    { id: 3, sessionId: 1, respondentName: '林博', respondentRole: '分析师', d7_1: 4, d7_2: 2, d7_3: 5, d7_4: 4, d7_5: 4 },
  ],
  2: [
    { id: 4, sessionId: 2, respondentName: '陈磊', respondentRole: 'PM', d7_1: 3, d7_2: 3, d7_3: 3, d7_4: 3, d7_5: 3 },
    { id: 5, sessionId: 2, respondentName: '苏涵', respondentRole: 'RD', d7_1: 3, d7_2: 3, d7_3: 3, d7_4: 3, d7_5: 3 },
  ],
}

export const mockMeasuredMatrix = {
  products: ['旌旗', 'FlightAware', 'RadarBox'],
  groups: [
    {
      dimension: 'D1 覆盖广度',
      rows: [
        { code: 'D1-1-1', name: '日跟踪航班架次', values: [{ v: 142000, s: 'collected' }, { v: 210000, s: 'collected' }, { v: 185000, s: 'collected' }] },
        { code: 'D1-1-2', name: 'ADS-B地面站接入数', values: [{ v: 18000, s: 'collected' }, { v: 42000, s: 'outdated' }, { v: 35000, s: 'collected' }] },
        { code: 'D1-2-1', name: '日跟踪船只数量', values: [{ v: 78000, s: 'collected' }, { v: 95000, s: 'collected' }, { v: 82000, s: 'collected' }] },
      ],
    },
    {
      dimension: 'D2 信息深度',
      rows: [
        { code: 'D2-1-1', name: '字段数量', values: [{ v: 45, s: 'collected' }, { v: 52, s: 'collected' }, { v: 48, s: 'collected' }] },
        { code: 'D2-2-1', name: '关系深度', values: [{ v: 3.2, s: 'collected' }, { v: 2.8, s: 'collected' }, { v: 3.5, s: 'collected' }] },
      ],
    },
    {
      dimension: 'D3 数据时效',
      rows: [
        { code: 'D3-1-1', name: '数据更新延迟(h)', values: [{ v: 12, s: 'collected' }, { v: 8, s: 'collected' }, { v: 48, s: 'outdated' }] },
      ],
    },
  ],
}

export const mockIndicatorTree: IndicatorTreeNode[] = [
  {
    key: 'D1', label: 'D1 覆盖广度', code: 'D1', type: 'dimension', weight: 0.15,
    children: [
      {
        key: 'D1-1', label: 'D1-1 航空域覆盖', code: 'D1-1', type: 'subDimension', weight: 0.5,
        children: [
          { key: 'D1-1-1', label: 'D1-1-1 日跟踪飞机架次', code: 'D1-1-1', type: 'indicator', weight: 0.4,
            data: { id: 1, subDimensionId: 1, code: 'D1-1-1', name: '日跟踪飞机架次', description: '系统每日可实时跟踪的飞机架次数量', direction: '正向', weight: 0.4, measurementMethod: '日均跟踪飞机架次（去重）', owner: '陈磊', sortOrder: 1, baseline: { id: 1, indicatorId: 1, baselineValue: 200000, sourceName: 'FR24公开数据', sourceUrl: 'https://flightradar24.com', updateCycle: '年度', ceilingValue: 300000, dynamicBestValue: 210000, dynamicBestProductName: 'FlightAware', isDynamicBestActive: true, version: 'BL-2026-01-001' } } as any },
          { key: 'D1-1-2', label: 'D1-1-2 ADS-B地面站接入数', code: 'D1-1-2', type: 'indicator', weight: 0.35,
            data: { id: 2, subDimensionId: 1, code: 'D1-1-2', name: 'ADS-B地面站接入数', description: '系统接入的ADS-B地面接收站数量', direction: '正向', weight: 0.35, measurementMethod: '接入地面站数量', owner: '苏涵', sortOrder: 2, baseline: { id: 2, indicatorId: 2, baselineValue: 40000, sourceName: 'FR24公开数据', sourceUrl: 'https://flightradar24.com', updateCycle: '季度', version: 'BL-2026-01-001' } } as any },
          { key: 'D1-1-3', label: 'D1-1-3 数据源接入数量', code: 'D1-1-3', type: 'indicator', weight: 0.25,
            data: { id: 3, subDimensionId: 1, code: 'D1-1-3', name: '数据源接入数量', description: '航空域数据源接入总数', direction: '正向', weight: 0.25, measurementMethod: '已接入数据源数量', owner: '林博', sortOrder: 3, baseline: { id: 3, indicatorId: 3, baselineValue: 5, sourceName: '内部评估', sourceUrl: '', updateCycle: '年度', version: 'BL-2026-01-001' } } as any },
        ],
      },
      {
        key: 'D1-2', label: 'D1-2 海事域覆盖', code: 'D1-2', type: 'subDimension', weight: 0.5,
        children: [
          { key: 'D1-2-1', label: 'D1-2-1 日跟踪船只数量', code: 'D1-2-1', type: 'indicator', weight: 0.4,
            data: { id: 4, subDimensionId: 2, code: 'D1-2-1', name: '日跟踪船只数量', description: '系统每日可实时跟踪的船只数量', direction: '正向', weight: 0.4, measurementMethod: '日均跟踪船只数（去重）', owner: '陈磊', sortOrder: 1, baseline: { id: 4, indicatorId: 4, baselineValue: 100000, sourceName: 'MT公开数据', sourceUrl: 'https://marinetraffic.com', updateCycle: '年度', ceilingValue: 150000, version: 'BL-2026-01-001' } } as any },
          { key: 'D1-2-2', label: 'D1-2-2 地理覆盖范围', code: 'D1-2-2', type: 'indicator', weight: 0.35,
            data: { id: 5, subDimensionId: 2, code: 'D1-2-2', name: '地理覆盖范围', description: '海事域地理覆盖范围百分比', direction: '正向', weight: 0.35, measurementMethod: '覆盖海域面积/全球海域面积 × 100%', owner: '苏涵', sortOrder: 2, baseline: { id: 5, indicatorId: 5, baselineValue: 100, sourceName: '理论天花板', sourceUrl: '', updateCycle: '年度', ceilingValue: 100, version: 'BL-2026-01-001' } } as any },
          { key: 'D1-2-3', label: 'D1-2-3 AIS数据源接入数', code: 'D1-2-3', type: 'indicator', weight: 0.25,
            data: { id: 6, subDimensionId: 2, code: 'D1-2-3', name: 'AIS数据源接入数', description: 'AIS数据源接入总数', direction: '正向', weight: 0.25, measurementMethod: '已接入AIS数据源数量', owner: '林博', sortOrder: 3, baseline: { id: 6, indicatorId: 6, baselineValue: 5, sourceName: '内部评估', sourceUrl: '', updateCycle: '年度', version: 'BL-2026-01-001' } } as any },
        ],
      },
    ],
  },
  { key: 'D2', label: 'D2 信息深度', code: 'D2', type: 'dimension', weight: 0.20, children: [] },
  { key: 'D3', label: 'D3 数据时效', code: 'D3', type: 'dimension', weight: 0.25, children: [] },
  { key: 'D4', label: 'D4 数据准确性', code: 'D4', type: 'dimension', weight: 0.15, children: [] },
  { key: 'D5', label: 'D5 数据一致性', code: 'D5', type: 'dimension', weight: 0.10, children: [] },
  { key: 'D6', label: 'D6 数据可信度', code: 'D6', type: 'dimension', weight: 0.05, children: [] },
  { key: 'D7', label: 'D7 用户感知价值', code: 'D7', type: 'dimension', weight: 0.10, children: [] },
]

export const mockEntityRelations: Record<number, { id: number; name: string; domain: string; instanceCount: number }[]> = {
  1: [
    { id: 3, name: '机场', domain: '航空域', instanceCount: 4200 },
    { id: 5, name: '航空公司', domain: '航空域', instanceCount: 860 },
  ],
  2: [
    { id: 4, name: '港口', domain: '海事域', instanceCount: 3500 },
  ],
  3: [
    { id: 1, name: '飞机', domain: '航空域', instanceCount: 142000 },
    { id: 5, name: '航空公司', domain: '航空域', instanceCount: 860 },
  ],
  4: [
    { id: 2, name: '船舶', domain: '海事域', instanceCount: 78000 },
  ],
  5: [
    { id: 1, name: '飞机', domain: '航空域', instanceCount: 142000 },
    { id: 3, name: '机场', domain: '航空域', instanceCount: 4200 },
  ],
}

export const mockEntityIndicatorMappings: Record<number, { code: string; name: string; measurementMethod: string; weight: number }[]> = {
  1: [
    { code: 'D1-1-1', name: '日跟踪飞机架次', measurementMethod: '日均跟踪飞机架次（去重）', weight: 0.4 },
    { code: 'D1-1-2', name: 'ADS-B地面站接入数', measurementMethod: '接入地面站数量', weight: 0.35 },
    { code: 'D1-1-3', name: '数据源接入数量', measurementMethod: '已接入数据源数量', weight: 0.25 },
  ],
  2: [
    { code: 'D1-2-1', name: '日跟踪船只数量', measurementMethod: '日均跟踪船只数（去重）', weight: 0.4 },
    { code: 'D1-2-2', name: '地理覆盖范围', measurementMethod: '覆盖海域面积/全球海域面积 × 100%', weight: 0.35 },
    { code: 'D1-2-3', name: 'AIS数据源接入数', measurementMethod: '已接入AIS数据源数量', weight: 0.25 },
  ],
  3: [
    { code: 'D2-1-1', name: '字段数量', measurementMethod: '实体属性字段总数', weight: 0.5 },
  ],
  4: [
    { code: 'D2-2-1', name: '关系深度', measurementMethod: '关联实体平均层级深度', weight: 0.5 },
  ],
  5: [
    { code: 'D1-1-1', name: '日跟踪飞机架次', measurementMethod: '日均跟踪飞机架次（去重）', weight: 0.4 },
  ],
}

export interface AiDatasourceAssessment {
  id: number
  sourceUrl: string
  sourceDescription: string
  status: 'pending' | 'evaluating' | 'completed' | 'error'
  suggestedName: string
  coveredEntityTypes: string[]
  coveredIndicatorCodes: string[]
  expectedValueRange: string
  commercialCost: '免费' | '低' | '高'
  technicalDifficulty: '低' | '中' | '高'
  estimatedIndexBoost: number
  recommendedPriority: '高' | '中' | '低'
  recommendedReason: string
  updateFrequency: string
  qualityRating: number
  isWrittenToRegistry: boolean
}

export const mockAiAssessments: AiDatasourceAssessment[] = [
  {
    id: 1, sourceUrl: 'https://aviationstack.com/api', sourceDescription: 'Aviation data API',
    status: 'completed', suggestedName: 'AviationStack API',
    coveredEntityTypes: ['飞机', '机场', '航空公司'],
    coveredIndicatorCodes: ['D1-1-1', 'D1-1-2', 'D1-1-3'],
    expectedValueRange: '120,000 - 160,000', commercialCost: '免费', technicalDifficulty: '低',
    estimatedIndexBoost: 2.3, recommendedPriority: '高',
    recommendedReason: '覆盖航空域核心实体，免费接入，技术难度低',
    updateFrequency: '实时', qualityRating: 4, isWrittenToRegistry: false,
  },
  {
    id: 2, sourceUrl: 'https://opensky-network.org', sourceDescription: 'Open ADS-B data network',
    status: 'completed', suggestedName: 'OpenSky Network',
    coveredEntityTypes: ['飞机'],
    coveredIndicatorCodes: ['D1-1-1', 'D1-1-2'],
    expectedValueRange: '80,000 - 120,000', commercialCost: '免费', technicalDifficulty: '中',
    estimatedIndexBoost: 1.5, recommendedPriority: '中',
    recommendedReason: '开源 ADS-B 数据，覆盖面广但更新频率略低',
    updateFrequency: '日更', qualityRating: 3, isWrittenToRegistry: false,
  },
]

export interface DatasourceRoiItem {
  name: string
  coveredIndicatorCount: number
  estimatedBoost: number
  cost: '免费' | '低' | '高'
  difficulty: '低' | '中' | '高'
  roiScore: number
  status: '已接入' | '待接入' | 'AI 推荐'
}

export const mockDatasourceRoi: DatasourceRoiItem[] = [
  { name: 'AviationStack API', coveredIndicatorCount: 3, estimatedBoost: 2.3, cost: '免费', difficulty: '低', roiScore: 9.2, status: 'AI 推荐' },
  { name: 'FlightRadar24', coveredIndicatorCount: 3, estimatedBoost: 1.8, cost: '免费', difficulty: '低', roiScore: 8.5, status: '已接入' },
  { name: 'MarineTraffic', coveredIndicatorCount: 2, estimatedBoost: 1.2, cost: '免费', difficulty: '低', roiScore: 6.8, status: '已接入' },
  { name: 'OpenSky Network', coveredIndicatorCount: 2, estimatedBoost: 1.5, cost: '免费', difficulty: '中', roiScore: 6.5, status: 'AI 推荐' },
  { name: 'Kpler', coveredIndicatorCount: 2, estimatedBoost: 0.8, cost: '高', difficulty: '中', roiScore: 3.2, status: '待接入' },
]

export function computeOverallIndex(): number {
  let sum = 0
  let weightSum = 0
  for (const ds of mockDimensionScores) {
    const s = ds.scores['旌旗']
    if (s !== null && s !== undefined) {
      sum += s * ds.weight
      weightSum += ds.weight
    }
  }
  return weightSum > 0 ? sum / weightSum * (1 / 1) : 0
}
