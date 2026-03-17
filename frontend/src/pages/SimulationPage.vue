<script setup lang="ts">
import { ref, computed, reactive, h, onMounted, watch } from 'vue'
import {
  NSelect, NSlider, NInputNumber, NButton, NSpace, NTag, NCard,
  NCollapse, NCollapseItem, NDataTable, NModal, NForm, NFormItem, NInput,
  NTabs, NTabPane, NUpload, NSpin, NEmpty,
  useMessage,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import VChart from 'vue-echarts'
import http from '../utils/http'
import { formatPercent, formatScore } from '../utils/format'
import type { IndicatorTreeNode } from '../types'

const message = useMessage()
const selectedGroup = ref<number | null>(null)
const groupOptions = ref<SelectOption[]>([])
const indicatorTree = ref<IndicatorTreeNode[]>([])
const dimensionScoresData = ref<any[]>([])

async function loadGroups() {
  try {
    const { data: res } = await http.get('/api/v1/evaluation-groups')
    groupOptions.value = res.data.map((g: any) => ({ label: g.name, value: g.id }))
    if (res.data.length && !selectedGroup.value) selectedGroup.value = res.data[0].id
  } catch {}
}

async function loadTree() {
  try {
    const { data: res } = await http.get('/api/v1/indicators/tree')
    indicatorTree.value = res.data
    Object.assign(indicators, buildIndicators())
  } catch {}
}

async function loadDimScores() {
  if (!selectedGroup.value) return
  try {
    const { data: res } = await http.get(`/api/v1/dashboard/overview?group_id=${selectedGroup.value}`)
    dimensionScoresData.value = res.data.dimensionScores
  } catch {}
}

onMounted(async () => {
  await loadGroups()
  await loadTree()
  await loadDimScores()
})

watch(selectedGroup, loadDimScores)

interface AdjustableIndicator {
  code: string
  name: string
  dimCode: string
  dimName: string
  subDimCode: string
  weight: number
  dimWeight: number
  subDimWeight: number
  originalScore: number
  currentScore: number
}

const indicators = reactive<AdjustableIndicator[]>(buildIndicators())

function buildIndicators(): AdjustableIndicator[] {
  const result: AdjustableIndicator[] = []
  for (const dim of indicatorTree.value) {
    if (!dim.children?.length) continue
    for (const sub of dim.children) {
      if (!sub.children?.length) continue
      for (const ind of sub.children) {
        const baseScore = 50 + Math.random() * 40
        result.push({
          code: ind.code,
          name: ind.label.replace(`${ind.code} `, ''),
          dimCode: dim.code,
          dimName: dim.label,
          subDimCode: sub.code,
          weight: ind.weight,
          dimWeight: dim.weight,
          subDimWeight: sub.weight,
          originalScore: Math.round(baseScore * 10) / 10,
          currentScore: Math.round(baseScore * 10) / 10,
        })
      }
    }
  }
  return result
}

function resetAll() {
  for (const ind of indicators) {
    ind.currentScore = ind.originalScore
  }
}

const originalDimScores = computed(() => {
  const result: Record<string, number> = {}
  for (const dim of dimensionScoresData.value) {
    const firstProduct = Object.keys(dim.scores)[0]
    result[dim.dimensionCode] = firstProduct ? (dim.scores[firstProduct] ?? 0) : 0
  }
  return result
})

const simulatedDimScores = computed(() => {
  const result: Record<string, number> = {}
  for (const dim of indicatorTree.value) {
    if (!dim.children?.length) {
      result[dim.code] = originalDimScores.value[dim.code] ?? 0
      continue
    }
    let dimScore = 0
    for (const sub of dim.children) {
      if (!sub.children?.length) continue
      let subScore = 0
      for (const ind of sub.children) {
        const adj = indicators.find(a => a.code === ind.code)
        subScore += (adj?.currentScore ?? 0) * ind.weight
      }
      dimScore += subScore * sub.weight
    }
    result[dim.code] = Math.round(dimScore * 10) / 10
  }
  return result
})

const originalOverall = computed(() => {
  let sum = 0
  for (const dim of dimensionScoresData.value) {
    const score = originalDimScores.value[dim.dimensionCode] ?? 0
    sum += score * (dim.weight ?? 0)
  }
  return Math.round(sum * 10) / 10
})

const simulatedOverall = computed(() => {
  let sum = 0
  for (const dim of dimensionScoresData.value) {
    const simScore = simulatedDimScores.value[dim.dimensionCode] ?? originalDimScores.value[dim.dimensionCode] ?? 0
    sum += simScore * (dim.weight ?? 0)
  }
  return Math.round(sum * 10) / 10
})

const overallDelta = computed(() => Math.round((simulatedOverall.value - originalOverall.value) * 10) / 10)

// 雷达图叠加对比
const radarOption = computed(() => {
  const dims = dimensionScoresData.value
  const dimNames = dims.map(d => d.dimensionName)
  const origValues = dims.map(d => originalDimScores.value[d.dimensionCode])
  const simValues = dims.map(d => simulatedDimScores.value[d.dimensionCode] ?? originalDimScores.value[d.dimensionCode])

  return {
    tooltip: { trigger: 'item' },
    legend: {
      bottom: 0,
      textStyle: { color: '#94A3B8', fontSize: 12 },
    },
    radar: {
      indicator: dimNames.map(name => ({ name, max: 100 })),
      shape: 'polygon' as const,
      radius: '65%',
      center: ['50%', '45%'],
      axisName: { color: '#94A3B8', fontSize: 11 },
      splitArea: { areaStyle: { color: ['rgba(59,130,246,0.02)', 'rgba(59,130,246,0.04)'] } },
      splitLine: { lineStyle: { color: '#1E293B' } },
      axisLine: { lineStyle: { color: '#1E293B' } },
    },
    series: [{
      type: 'radar',
      data: [
        {
          name: '推演前',
          value: origValues,
          lineStyle: { color: '#64748B', width: 2, type: 'dashed' as const },
          areaStyle: { color: 'rgba(100,116,139,0.08)' },
          symbol: 'circle',
          symbolSize: 4,
          itemStyle: { color: '#64748B' },
        },
        {
          name: '推演后',
          value: simValues,
          lineStyle: { color: '#3B82F6', width: 2 },
          areaStyle: { color: 'rgba(59,130,246,0.15)' },
          symbol: 'circle',
          symbolSize: 4,
          itemStyle: { color: '#3B82F6' },
        },
      ],
    }],
  }
})

// ROI 排序表
const roiData = computed(() =>
  indicators
    .map(ind => {
      const maxScore = 100
      const gap = maxScore - ind.currentScore
      const weightContrib = ind.weight * ind.subDimWeight * ind.dimWeight
      const roi = gap * weightContrib
      return {
        code: ind.code,
        name: ind.name,
        currentScore: ind.currentScore,
        gap: Math.round(gap * 10) / 10,
        weightContrib: Math.round(weightContrib * 10000) / 10000,
        roi: Math.round(roi * 100) / 100,
      }
    })
    .sort((a, b) => b.roi - a.roi)
    .slice(0, 10),
)

const roiColumns: DataTableColumns = [
  { title: '排名', key: 'rank', width: 60, render: (_: any, idx: number) => idx + 1 },
  { title: '指标', key: 'name', width: 180 },
  { title: '当前得分', key: 'currentScore', width: 90 },
  { title: '提升空间', key: 'gap', width: 90 },
  { title: '权重贡献', key: 'weightContrib', width: 100, render: (row: any) => (row.weightContrib * 100).toFixed(2) + '%' },
  { title: 'ROI', key: 'roi', width: 80 },
]

// 保存快照弹窗
const showSaveModal = ref(false)
const saveForm = ref({ name: '', note: '' })

async function handleSave() {
  if (!saveForm.value.name.trim()) { message.warning('请输入快照名称'); return }
  try {
    const adjustments: Record<string, number> = {}
    for (const ind of indicators) {
      if (ind.currentScore !== ind.originalScore) adjustments[ind.code] = ind.currentScore
    }
    await http.post('/api/v1/simulation/snapshots', {
      name: saveForm.value.name,
      evaluation_group_id: selectedGroup.value,
      adjustments,
      original_overall: originalOverall.value,
      simulated_overall: simulatedOverall.value,
      note: saveForm.value.note,
    })
    message.success(`推演快照「${saveForm.value.name}」已保存`)
    showSaveModal.value = false
  } catch { message.error('保存失败') }
}

// 按维度分组指标
const groupedByDim = computed(() => {
  const map = new Map<string, AdjustableIndicator[]>()
  for (const ind of indicators) {
    if (!map.has(ind.dimCode)) map.set(ind.dimCode, [])
    map.get(ind.dimCode)!.push(ind)
  }
  return map
})

// ROI Tab 切换
const roiTab = ref<'indicator' | 'datasource'>('indicator')

// 数据源 ROI 表
interface DatasourceRoiItem {
  name: string
  coveredIndicatorCount: number
  estimatedBoost: number
  cost: string
  difficulty: string
  roiScore: number
  status: string
}

const datasourceRoiData = ref<DatasourceRoiItem[]>([])

const dsRoiColumns: DataTableColumns<DatasourceRoiItem> = [
  { title: '数据源名称', key: 'name', width: 160 },
  { title: '覆盖指标', key: 'coveredIndicatorCount', width: 80, align: 'center' },
  { title: '预计提升', key: 'estimatedBoost', width: 90, render: (row) => h('span', { style: { color: '#10B981' } }, `+${row.estimatedBoost}`) },
  { title: '成本', key: 'cost', width: 70, render: (row) => h(NTag, { size: 'tiny', type: row.cost === '免费' ? 'success' : row.cost === '低' ? 'warning' : 'error', bordered: false }, () => row.cost) },
  { title: '难度', key: 'difficulty', width: 70, render: (row) => h(NTag, { size: 'tiny', type: row.difficulty === '低' ? 'success' : row.difficulty === '中' ? 'warning' : 'error', bordered: false }, () => row.difficulty) },
  { title: 'ROI', key: 'roiScore', width: 70, align: 'center' },
  { title: '状态', key: 'status', width: 100, render: (row) => h(NTag, { size: 'small', bordered: false, type: row.status === '已接入' ? 'success' : row.status === '待接入' ? 'warning' : 'info', style: row.status === 'AI 推荐' ? { background: '#164E63', color: '#06B6D4' } : undefined }, () => row.status === 'AI 推荐' ? `✨ ${row.status}` : row.status) },
]

// AI 评估弹窗
const showAiModal = ref(false)
const aiForm = ref({ url: '', description: '' })
const aiStatus = ref<'idle' | 'evaluating' | 'completed' | 'error'>('idle')
const aiResult = ref<any>(null)

async function startAiAssessment() {
  if (!aiForm.value.url.trim() && !aiForm.value.description.trim()) {
    message.warning('请输入数据源 URL 或描述')
    return
  }
  aiStatus.value = 'evaluating'
  try {
    const { data: res } = await http.post('/api/v1/agents/ai-assess', {
      source_url: aiForm.value.url,
      source_description: aiForm.value.description,
    })
    aiResult.value = res.data
    aiStatus.value = 'completed'
  } catch {
    aiStatus.value = 'error'
    message.error('AI 评估失败')
  }
}

function resetAiAssessment() {
  aiStatus.value = 'idle'
  aiResult.value = null
}

async function writeToRegistry() {
  if (!aiResult.value) return
  try {
    await http.post('/api/v1/datasources', {
      name: aiResult.value.suggestedName,
      url: aiForm.value.url,
      source_type: '公开免费',
      update_frequency: aiResult.value.updateFrequency || '不定期',
      quality_rating: aiResult.value.qualityRating || 3,
    })
    message.success(`「${aiResult.value.suggestedName}」已写入数据源台账`)
    showAiModal.value = false
    resetAiAssessment()
    aiForm.value = { url: '', description: '' }
  } catch { message.error('写入失败') }
}

function openAiModal() {
  resetAiAssessment()
  aiForm.value = { url: '', description: '' }
  showAiModal.value = true
}
</script>

<template>
  <div class="simulation-page">
    <header class="page-header">
      <div>
        <h1>模拟推演</h1>
        <p class="page-desc">调整指标实测值，实时预览得分变化与提分 ROI</p>
      </div>
      <n-space>
        <n-select v-model:value="selectedGroup" :options="groupOptions" style="width: 220px" size="small" />
        <n-button size="small" @click="resetAll">重置</n-button>
        <n-button size="small" type="primary" @click="showSaveModal = true">保存快照</n-button>
      </n-space>
    </header>

    <div class="sim-layout">
      <!-- 左侧：指标调整面板 -->
      <div class="adjust-panel card-base">
        <div class="panel-title">指标调整面板</div>
        <n-collapse :default-expanded-names="['D1']">
          <n-collapse-item v-for="[dimCode, inds] in groupedByDim" :key="dimCode" :title="inds[0].dimName" :name="dimCode">
            <div class="indicator-adjust-list">
              <div v-for="ind in inds" :key="ind.code" class="indicator-adjust-item">
                <div class="ind-adjust-header">
                  <span class="ind-adjust-name">{{ ind.code }} {{ ind.name }}</span>
                  <span class="ind-adjust-delta font-data" :class="{ positive: ind.currentScore > ind.originalScore, negative: ind.currentScore < ind.originalScore }">
                    {{ ind.currentScore > ind.originalScore ? '+' : '' }}{{ (ind.currentScore - ind.originalScore).toFixed(1) }}
                  </span>
                </div>
                <div class="ind-adjust-controls">
                  <n-slider v-model:value="ind.currentScore" :min="0" :max="100" :step="0.5" style="flex: 1" />
                  <n-input-number v-model:value="ind.currentScore" :min="0" :max="100" :step="0.5" :precision="1" size="tiny" style="width: 80px" :show-button="false" />
                </div>
              </div>
            </div>
          </n-collapse-item>
        </n-collapse>
      </div>

      <!-- 右侧：结果面板 -->
      <div class="result-panel">
        <!-- 综合指数变化 -->
        <div class="index-change card-base">
          <div class="index-item">
            <span class="index-label">推演前</span>
            <span class="index-value font-data">{{ originalOverall }}</span>
          </div>
          <div class="index-arrow">→</div>
          <div class="index-item">
            <span class="index-label">推演后</span>
            <span class="index-value font-data" style="color: #3B82F6">{{ simulatedOverall }}</span>
          </div>
          <div class="index-item">
            <span class="index-label">变化</span>
            <span class="index-value font-data" :class="{ positive: overallDelta > 0, negative: overallDelta < 0 }">
              {{ overallDelta > 0 ? '+' : '' }}{{ overallDelta }}
            </span>
          </div>
        </div>

        <!-- 雷达图叠加对比 -->
        <div class="card-base radar-compare-card">
          <div class="panel-title">推演前 vs 推演后</div>
          <div class="radar-wrapper">
            <v-chart :option="radarOption" autoresize style="height: 100%; width: 100%" />
          </div>
        </div>

        <!-- ROI 排序表 -->
        <div class="card-base roi-card">
          <div class="roi-card-header">
            <div class="panel-title" style="margin-bottom: 0">提分 ROI 排序</div>
            <n-button size="tiny" type="info" @click="openAiModal">✨ 评估新数据源</n-button>
          </div>
          <n-tabs v-model:value="roiTab" type="line" size="small">
            <n-tab-pane name="indicator" tab="指标维度">
              <n-data-table :columns="roiColumns" :data="roiData" :bordered="false" size="small" :pagination="false" />
            </n-tab-pane>
            <n-tab-pane name="datasource" tab="数据源维度">
              <n-data-table :columns="dsRoiColumns" :data="datasourceRoiData" :bordered="false" size="small" :pagination="false" :row-class-name="(row: any) => row.status === 'AI 推荐' ? 'ai-recommend-row' : ''" />
            </n-tab-pane>
          </n-tabs>
        </div>
      </div>
    </div>

    <!-- 保存快照弹窗 -->
    <n-modal v-model:show="showSaveModal" preset="card" title="保存推演快照" style="width: 440px" :mask-closable="false">
      <n-form label-placement="left" label-width="80" :model="saveForm">
        <n-form-item label="快照名称" required>
          <n-input v-model:value="saveForm.name" placeholder="如：Q1 提分方案 A" />
        </n-form-item>
        <n-form-item label="备注">
          <n-input v-model:value="saveForm.note" type="textarea" :rows="2" placeholder="可选" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showSaveModal = false">取消</n-button>
          <n-button type="primary" @click="handleSave">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- AI 评估新数据源弹窗 -->
    <n-modal v-model:show="showAiModal" preset="card" title="评估新数据源" style="width: 680px" :mask-closable="false">
      <div class="ai-modal-body">
        <!-- 输入区 -->
        <div class="ai-input-section">
          <div class="ai-section-label">数据源信息</div>
          <div class="ai-input-row">
            <n-input v-model:value="aiForm.url" placeholder="输入数据源 URL" style="flex: 1" :disabled="aiStatus === 'evaluating'" />
            <n-upload :max="1" :show-file-list="false" :disabled="aiStatus === 'evaluating'">
              <n-button size="small" :disabled="aiStatus === 'evaluating'">↑ 上传文件</n-button>
            </n-upload>
          </div>
          <n-input v-model:value="aiForm.description" type="textarea" :rows="2" placeholder="描述该数据源的内容和用途..." :disabled="aiStatus === 'evaluating'" />
          <n-button type="primary" block :loading="aiStatus === 'evaluating'" :disabled="aiStatus === 'evaluating'" @click="startAiAssessment">
            ✨ 开始 AI 评估
          </n-button>
        </div>

        <!-- 评估结果 -->
        <div v-if="aiStatus === 'evaluating'" class="ai-loading">
          <n-spin size="large" />
          <span class="ai-loading-text">AI 评估中，请稍候...</span>
        </div>

        <div v-else-if="aiStatus === 'completed' && aiResult" class="ai-result-section">
          <div class="ai-result-grid">
            <div class="ai-result-left">
              <div class="ai-section-label">覆盖实体类型</div>
              <div class="ai-tags">
                <n-tag v-for="et in aiResult.coveredEntityTypes" :key="et" size="small" :bordered="false" type="info">{{ et }}</n-tag>
              </div>
              <div class="ai-section-label" style="margin-top: 12px">覆盖三级指标</div>
              <div class="ai-tags">
                <n-tag v-for="code in aiResult.coveredIndicatorCodes" :key="code" size="small" :bordered="false">{{ code }}</n-tag>
              </div>
              <div class="ai-section-label" style="margin-top: 12px">预期实测值区间</div>
              <span class="ai-value font-data">{{ aiResult.expectedValueRange }}</span>
              <div class="ai-section-label" style="margin-top: 12px">推荐理由</div>
              <span class="ai-reason">{{ aiResult.recommendedReason }}</span>
            </div>
            <div class="ai-result-right">
              <div class="ai-rating-card">
                <span class="ai-rating-label">采集成本</span>
                <span class="ai-rating-value" :class="aiResult.commercialCost === '免费' ? 'good' : aiResult.commercialCost === '低' ? 'warn' : 'bad'">{{ aiResult.commercialCost }}</span>
              </div>
              <div class="ai-rating-card">
                <span class="ai-rating-label">接入难度</span>
                <span class="ai-rating-value" :class="aiResult.technicalDifficulty === '低' ? 'good' : aiResult.technicalDifficulty === '中' ? 'warn' : 'bad'">{{ aiResult.technicalDifficulty }}</span>
              </div>
              <div class="ai-rating-card">
                <span class="ai-rating-label">预估提升</span>
                <span class="ai-rating-value boost font-data">+{{ aiResult.estimatedIndexBoost }}</span>
              </div>
              <div class="ai-rating-card">
                <span class="ai-rating-label">推荐优先级</span>
                <span class="ai-rating-value" :class="aiResult.recommendedPriority === '高' ? 'warn' : aiResult.recommendedPriority === '中' ? 'good' : 'bad'">{{ aiResult.recommendedPriority }}</span>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="aiStatus === 'error'" class="ai-error">
          <n-empty description="评估失败，请重试" />
        </div>
      </div>

      <template #footer>
        <n-space justify="end">
          <n-button @click="showAiModal = false">取消</n-button>
          <n-button v-if="aiStatus === 'completed' || aiStatus === 'error'" @click="resetAiAssessment">重新评估</n-button>
          <n-button v-if="aiStatus === 'completed'" type="primary" @click="writeToRegistry">写入台账</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.simulation-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.page-header h1 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.page-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin: 4px 0 0;
}

.panel-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.sim-layout {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 16px;
  height: calc(100vh - 130px);
}

.adjust-panel {
  overflow-y: auto;
}

.result-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
  overflow-y: auto;
}

.indicator-adjust-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.indicator-adjust-item {
  padding: 8px;
  border-radius: 4px;
  background: rgba(30, 41, 59, 0.3);
}

.ind-adjust-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.ind-adjust-name {
  font-size: 12px;
  color: var(--text-secondary);
}

.ind-adjust-delta {
  font-size: 12px;
}

.positive { color: #10B981; }
.negative { color: #EF4444; }

.ind-adjust-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

/* 综合指数变化 */
.index-change {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 16px 20px;
}

.index-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.index-label {
  font-size: 12px;
  color: var(--text-muted);
}

.index-value {
  font-size: 24px;
  font-weight: 700;
}

.index-arrow {
  font-size: 20px;
  color: var(--text-muted);
}

.radar-compare-card {
  flex: 1;
  min-height: 300px;
}

.radar-wrapper {
  height: 280px;
}

.roi-card {
  flex-shrink: 0;
}

.roi-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

:deep(.ai-recommend-row) {
  background: rgba(6, 182, 212, 0.06) !important;
}

/* AI 评估弹窗 */
.ai-modal-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ai-input-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ai-input-row {
  display: flex;
  gap: 10px;
}

.ai-section-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-muted);
}

.ai-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 32px 0;
}

.ai-loading-text {
  font-size: 13px;
  color: var(--text-muted);
}

.ai-result-section {
  border-top: 1px solid var(--border);
  padding-top: 16px;
}

.ai-result-grid {
  display: grid;
  grid-template-columns: 1fr 200px;
  gap: 16px;
}

.ai-result-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ai-result-right {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ai-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 4px;
}

.ai-value {
  font-size: 14px;
  color: var(--text-primary);
}

.ai-reason {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.ai-rating-card {
  background: var(--bg-elevated);
  border-radius: 8px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ai-rating-label {
  font-size: 11px;
  color: var(--text-muted);
}

.ai-rating-value {
  font-size: 16px;
  font-weight: 600;
}

.ai-rating-value.good { color: #10B981; }
.ai-rating-value.warn { color: #F59E0B; }
.ai-rating-value.bad { color: #EF4444; }
.ai-rating-value.boost { color: #3B82F6; font-size: 20px; }

.ai-error {
  padding: 24px 0;
}
</style>
