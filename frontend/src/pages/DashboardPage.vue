<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import {
  NSelect, NDrawer, NDrawerContent, NTag, NSpace, NCollapse, NCollapseItem,
  NProgress, NButton, NPopover, NEmpty, useMessage,
} from 'naive-ui'
import { useRouter } from 'vue-router'
import GaugeChart from '../components/charts/GaugeChart.vue'
import RadarChart from '../components/charts/RadarChart.vue'
import HeatmapChart from '../components/charts/HeatmapChart.vue'
import TrendChart from '../components/charts/TrendChart.vue'
import http from '../utils/http'
import { formatScore, formatPercent, getScoreColor, getStatusLabel, getStatusType } from '../utils/format'

const router = useRouter()
const message = useMessage()
const selectedGroup = ref<number | null>(null)
const evalGroups = ref<any[]>([])
const showGroupPopover = ref(false)
const hasGroups = computed(() => evalGroups.value.length > 0)

const overviewData = ref<any>(null)
const heatmapData = ref<any[]>([])
const trendData = ref<any[]>([])

async function loadGroups() {
  try {
    const { data: res } = await http.get('/api/v1/evaluation-groups')
    evalGroups.value = res.data
    if (res.data.length && !selectedGroup.value) {
      const def = res.data.find((g: any) => g.isDefault) || res.data[0]
      selectedGroup.value = def.id
    }
  } catch {}
}

async function loadDashboard() {
  if (!selectedGroup.value) return
  try {
    const [ov, hm, tr] = await Promise.all([
      http.get(`/api/v1/dashboard/overview?group_id=${selectedGroup.value}`),
      http.get(`/api/v1/dashboard/heatmap?group_id=${selectedGroup.value}`),
      http.get(`/api/v1/dashboard/trend?group_id=${selectedGroup.value}`),
    ])
    overviewData.value = ov.data.data
    heatmapData.value = hm.data.data
    trendData.value = tr.data.data
  } catch { message.error('加载大盘数据失败') }
}

onMounted(async () => {
  await loadGroups()
  await loadDashboard()
})

watch(selectedGroup, loadDashboard)

function selectGroup(id: number) {
  selectedGroup.value = id
  showGroupPopover.value = false
}

function goToGroupManagement() {
  showGroupPopover.value = false
  router.push('/settings/products')
}

const productNames = computed(() => overviewData.value?.productNames ?? [])
const overallScore = computed(() => {
  if (!overviewData.value) return 0
  const first = productNames.value[0]
  return overviewData.value.overallScores?.[first] ?? 0
})

const dimensionScores = computed(() => overviewData.value?.dimensionScores ?? [])

const scoreTableRows = computed(() =>
  dimensionScores.value.map((d: any) => ({
    ...d,
    products: productNames.value.map((name: string) => ({
      name,
      score: d.scores[name],
    })),
  }))
)

const drawerVisible = ref(false)
const drillData = ref<any>(null)

const drillDimensionScores = computed<Record<string, number | null>>(() => {
  if (!drillData.value) return {}
  const dim = dimensionScores.value.find((d: any) => d.dimensionCode === drillData.value.dimensionCode)
  return dim?.scores ?? {}
})

async function openDrill(dimensionCode: string) {
  try {
    const { data: res } = await http.get(`/api/v1/dashboard/drill-down/${dimensionCode}?group_id=${selectedGroup.value}`)
    drillData.value = res.data
    drawerVisible.value = true
  } catch { message.error('加载下钻数据失败') }
}
</script>

<template>
  <div class="dashboard-page">
    <header class="page-header">
      <div>
        <h1>竞争力大盘</h1>
        <p class="page-desc">数据竞争力全景视图</p>
      </div>
      <div class="header-controls">
        <n-popover v-model:show="showGroupPopover" trigger="click" placement="bottom-end" :width="280">
          <template #trigger>
            <n-button size="small" secondary>
              {{ evalGroups.find((g: any) => g.id === selectedGroup)?.name ?? '选择评估组' }} ▾
            </n-button>
          </template>
          <div class="group-popover">
            <div class="group-popover-title">评估组列表</div>
            <div
              v-for="g in evalGroups"
              :key="g.id"
              class="group-popover-item"
              :class="{ active: g.id === selectedGroup }"
              @click="selectGroup(g.id)"
            >
              <span>{{ g.name }}</span>
              <n-tag v-if="g.isDefault" size="tiny" type="info">默认</n-tag>
              <n-tag v-if="g.isArchived" size="tiny">归档</n-tag>
            </div>
            <div class="group-popover-footer" @click="goToGroupManagement">
              ⚙ 管理评估组
            </div>
          </div>
        </n-popover>
      </div>
    </header>

    <!-- 空状态 -->
    <template v-if="!hasGroups">
      <div class="empty-state card-base">
        <n-empty description="暂无评估组">
          <template #extra>
            <n-button type="primary" size="small" @click="router.push('/settings/products')">前往创建评估组</n-button>
          </template>
        </n-empty>
      </div>
    </template>

    <!-- Row 1: Overall Index + Radar + Score Table -->
    <div v-if="hasGroups" class="dashboard-grid">
      <div class="card-base gauge-card">
        <div class="card-title">综合竞争力指数</div>
        <div class="gauge-wrapper">
          <GaugeChart :score="overallScore" label="旌旗" />
        </div>
      </div>

      <div class="card-base radar-card">
        <div class="card-title">七维雷达图</div>
        <div class="chart-wrapper">
          <RadarChart :dimension-scores="dimensionScores" :product-names="productNames" />
        </div>
      </div>

      <div class="card-base table-card">
        <div class="card-title">竞品得分对比</div>
        <div class="score-table-wrapper">
          <table class="score-table">
            <thead>
              <tr>
                <th>维度</th>
                <th>权重</th>
                <th v-for="name in productNames" :key="name">{{ name }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="row in scoreTableRows"
                :key="row.dimensionCode"
                class="score-row"
                @click="openDrill(row.dimensionCode)"
              >
                <td>{{ row.dimensionName }}</td>
                <td class="font-data">{{ formatPercent(row.weight) }}</td>
                <td
                  v-for="p in row.products"
                  :key="p.name"
                  class="font-data"
                  :style="{ color: getScoreColor(p.score) }"
                >
                  {{ formatScore(p.score) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Row 2: Heatmap + Trend -->
    <div v-if="hasGroups" class="dashboard-row2">
      <div class="card-base heatmap-card">
        <div class="card-title">产品 × 维度 得分热力图</div>
        <div class="chart-wrapper">
          <HeatmapChart :data="heatmapData" />
        </div>
      </div>
      <div class="card-base trend-card">
        <div class="card-title">综合指数趋势</div>
        <div class="chart-wrapper">
          <TrendChart :data="trendData" :product-names="productNames" />
        </div>
      </div>
    </div>

    <!-- Drill-down Drawer -->
    <n-drawer v-model:show="drawerVisible" :width="520" placement="right">
      <n-drawer-content v-if="drillData" :title="`${drillData.dimensionName} · 得分 ${formatScore(drillData.dimensionScore)} · 权重 ${formatPercent(drillData.dimensionWeight)}`" closable>
        <!-- 竞品维度得分对比条 -->
        <div class="compare-bar-section">
          <div class="compare-bar-title">竞品维度得分对比</div>
          <div class="compare-bars">
            <div v-for="name in productNames" :key="name" class="compare-bar-item">
              <span class="compare-bar-label">{{ name }}</span>
              <div class="compare-bar-track">
                <div
                  class="compare-bar-fill"
                  :style="{
                    width: `${drillDimensionScores[name] ?? 0}%`,
                    background: getScoreColor(drillDimensionScores[name] ?? null),
                  }"
                />
              </div>
              <span class="compare-bar-value font-data" :style="{ color: getScoreColor(drillDimensionScores[name] ?? null) }">
                {{ formatScore(drillDimensionScores[name] ?? null) }}
              </span>
            </div>
          </div>
        </div>

        <n-collapse default-expanded-names="all" :accordion="false">
          <n-collapse-item
            v-for="sub in drillData.subDimensions"
            :key="sub.code"
            :title="`${sub.code} ${sub.name} (权重 ${formatPercent(sub.weight)})`"
            :name="sub.code"
          >
            <div class="drill-indicators">
              <div
                v-for="ind in sub.indicators"
                :key="ind.code"
                class="drill-indicator-row"
              >
                <div class="drill-ind-header">
                  <span class="drill-ind-name">{{ ind.code }} {{ ind.name }}</span>
                  <n-tag :type="getStatusType(ind.dataStatus)" size="small" round>
                    {{ getStatusLabel(ind.dataStatus) }}
                  </n-tag>
                </div>
                <div class="drill-ind-metrics">
                  <div class="drill-metric">
                    <span class="drill-metric-label">得分</span>
                    <span class="drill-metric-value font-data" :style="{ color: getScoreColor(ind.score) }">
                      {{ formatScore(ind.score) }}
                    </span>
                  </div>
                  <div class="drill-metric">
                    <span class="drill-metric-label">实测值</span>
                    <span class="drill-metric-value font-data">{{ ind.measuredValue ?? '—' }}</span>
                  </div>
                  <div class="drill-metric">
                    <span class="drill-metric-label">基线值</span>
                    <span class="drill-metric-value font-data">
                      {{ ind.baselineValue }}
                      <span v-if="ind.isDynamicBest" class="dynamic-mark">⚡</span>
                    </span>
                  </div>
                  <div class="drill-metric">
                    <span class="drill-metric-label">基线类型</span>
                    <span class="drill-metric-value">{{ ind.baselineType }}</span>
                  </div>
                </div>
                <div v-if="ind.entityName || ind.datasourceName" class="drill-ind-links">
                  <span v-if="ind.entityName" class="drill-link">实体: {{ ind.entityName }}</span>
                  <span v-if="ind.datasourceName" class="drill-link">数据源: {{ ind.datasourceName }}</span>
                </div>
                <n-progress
                  v-if="ind.score !== null"
                  :percentage="ind.score"
                  :show-indicator="false"
                  :height="4"
                  :border-radius="2"
                  :color="getScoreColor(ind.score)"
                  rail-color="#1E293B"
                  style="margin-top: 8px"
                />
              </div>
            </div>
          </n-collapse-item>
        </n-collapse>
      </n-drawer-content>
    </n-drawer>
  </div>
</template>

<style scoped>
.dashboard-page {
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

.header-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.card-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 240px 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.gauge-wrapper {
  height: 200px;
}

.chart-wrapper {
  height: 280px;
}

.radar-card .chart-wrapper {
  height: 260px;
}

.score-table-wrapper {
  overflow: auto;
  max-height: 260px;
}

.score-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.score-table th {
  text-align: left;
  padding: 8px 10px;
  color: var(--text-muted);
  font-weight: 500;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

.score-table td {
  padding: 8px 10px;
  border-bottom: 1px solid rgba(30, 41, 59, 0.5);
}

.score-row {
  cursor: pointer;
  transition: background 0.15s;
}

.score-row:hover {
  background: rgba(59, 130, 246, 0.05);
}

.dashboard-row2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.heatmap-card .chart-wrapper,
.trend-card .chart-wrapper {
  height: 260px;
}

.drill-indicators {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.drill-indicator-row {
  padding: 12px;
  background: rgba(30, 41, 59, 0.3);
  border-radius: 6px;
  border: 1px solid var(--border);
}

.drill-ind-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.drill-ind-name {
  font-weight: 500;
  font-size: 13px;
}

.drill-ind-metrics {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.drill-metric {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.drill-metric-label {
  font-size: 11px;
  color: var(--text-muted);
}

.drill-metric-value {
  font-size: 14px;
  font-weight: 500;
}

.dynamic-mark {
  color: #F59E0B;
}

.drill-ind-links {
  display: flex;
  gap: 12px;
  margin-top: 8px;
}

.drill-link {
  font-size: 12px;
  color: var(--accent);
  cursor: pointer;
}

.drill-link:hover {
  text-decoration: underline;
}

/* 评估组 Popover */
.group-popover-title {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
  font-weight: 500;
}

.group-popover-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  transition: background 0.15s;
}

.group-popover-item:hover {
  background: rgba(59, 130, 246, 0.08);
}

.group-popover-item.active {
  background: rgba(59, 130, 246, 0.12);
  color: #3B82F6;
}

.group-popover-footer {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
  font-size: 12px;
  color: var(--text-muted);
  cursor: pointer;
  text-align: center;
}

.group-popover-footer:hover {
  color: #3B82F6;
}

/* 空状态 */
.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

/* 竞品对比条 */
.compare-bar-section {
  margin-bottom: 16px;
  padding: 12px;
  background: rgba(30, 41, 59, 0.3);
  border-radius: 6px;
  border: 1px solid var(--border);
}

.compare-bar-title {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 10px;
  font-weight: 500;
}

.compare-bars {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.compare-bar-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.compare-bar-label {
  min-width: 80px;
  font-size: 12px;
  color: var(--text-secondary);
}

.compare-bar-track {
  flex: 1;
  height: 8px;
  background: #1E293B;
  border-radius: 4px;
  overflow: hidden;
}

.compare-bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.compare-bar-value {
  min-width: 40px;
  text-align: right;
  font-size: 13px;
  font-weight: 600;
}
</style>
