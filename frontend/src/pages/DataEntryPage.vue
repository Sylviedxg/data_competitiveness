<script setup lang="ts">
import { ref, computed, reactive, onMounted, watch } from 'vue'
import {
  NTabs, NTabPane, NSelect, NButton, NTag, NInputNumber, NSpace, NDataTable, NCard,
  NModal, NForm, NFormItem, NInput, NDatePicker, useMessage,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import http from '../utils/http'
import { getStatusLabel, getStatusType } from '../utils/format'

const message = useMessage()
const activeTab = ref('measured')
const selectedGroup = ref<number | null>(null)
const groupOptions = ref<SelectOption[]>([])
const matrixData = ref<any>(null)

async function loadGroups() {
  try {
    const { data: res } = await http.get('/api/v1/evaluation-groups')
    groupOptions.value = res.data.map((g: any) => ({ label: g.name, value: g.id }))
    if (res.data.length && !selectedGroup.value) selectedGroup.value = res.data[0].id
  } catch { message.error('加载评估组失败') }
}

async function loadMatrix() {
  if (!selectedGroup.value) return
  try {
    const { data: res } = await http.get(`/api/v1/data-entry/matrix?group_id=${selectedGroup.value}`)
    matrixData.value = res.data
  } catch { message.error('加载矩阵失败') }
}

onMounted(async () => {
  await loadGroups()
  await loadMatrix()
  await loadSessions()
})

watch(selectedGroup, loadMatrix)

// 内联编辑状态
const editingCell = ref<{ groupIdx: number; rowIdx: number; colIdx: number } | null>(null)
const editingValue = ref<number | null>(null)

function startEdit(groupIdx: number, rowIdx: number, colIdx: number, currentValue: number | null) {
  editingCell.value = { groupIdx, rowIdx, colIdx }
  editingValue.value = currentValue
}

async function confirmEdit() {
  if (!editingCell.value || !matrixData.value) return
  const { groupIdx, rowIdx, colIdx } = editingCell.value
  const row = matrixData.value.groups[groupIdx].rows[rowIdx]
  const productId = matrixData.value.productIds[colIdx]
  try {
    await http.put('/api/v1/data-entry/values', {
      evaluation_group_id: selectedGroup.value,
      product_id: productId,
      indicator_id: row.indicatorId,
      measured_value: editingValue.value,
      data_status: editingValue.value !== null ? 'collected' : 'pending',
    })
    row.values[colIdx].v = editingValue.value
    row.values[colIdx].s = editingValue.value !== null ? 'collected' : 'pending'
    editingCell.value = null
    message.success('已保存')
  } catch { message.error('保存失败') }
}

function cancelEdit() {
  editingCell.value = null
}

function isEditing(groupIdx: number, rowIdx: number, colIdx: number) {
  const e = editingCell.value
  return e?.groupIdx === groupIdx && e?.rowIdx === rowIdx && e?.colIdx === colIdx
}

// 新建访谈期次弹窗
const showSessionModal = ref(false)
const sessionForm = ref({ name: '', startDate: null as number | null, endDate: null as number | null, productIds: [] as number[] })
const sessions = ref<any[]>([])

const productSelectOptions = computed<SelectOption[]>(() => {
  if (!matrixData.value) return []
  return matrixData.value.productNames.map((name: string, i: number) => ({ label: name, value: matrixData.value.productIds[i] }))
})

async function loadSessions() {
  try {
    const { data: res } = await http.get('/api/v1/d7/sessions')
    sessions.value = res.data
    if (res.data.length && !selectedSession.value) selectedSession.value = res.data[0].id
  } catch {}
}

async function handleSessionSubmit() {
  if (!sessionForm.value.name.trim()) { message.warning('请输入期次名称'); return }
  try {
    const date = sessionForm.value.startDate ? new Date(sessionForm.value.startDate).toISOString().slice(0, 10) : new Date().toISOString().slice(0, 10)
    await http.post('/api/v1/d7/sessions', {
      name: sessionForm.value.name,
      interview_date: date,
      evaluation_group_id: selectedGroup.value,
    })
    showSessionModal.value = false
    message.success('访谈期次已创建')
    await loadSessions()
  } catch { message.error('创建失败') }
}

const productNames = computed(() => matrixData.value?.productNames ?? [])

// 重算得分
const recalculating = ref(false)
async function handleRecalculate() {
  if (!selectedGroup.value) { message.warning('请先选择评估组'); return }
  recalculating.value = true
  try {
    await http.post(`/api/v1/scores/recalculate?group_id=${selectedGroup.value}`)
    message.success('得分已重算，可前往竞争力大盘查看')
  } catch { message.error('重算失败') }
  finally { recalculating.value = false }
}

const statusCounts = computed(() => {
  let collected = 0, outdated = 0, unavailable = 0, pending = 0
  if (matrixData.value) {
    matrixData.value.groups.forEach((g: any) => {
      g.rows.forEach((r: any) => {
        r.values.forEach((v: any) => {
          // collected 和 confirmed 都算作已采集
          if (v.s === 'collected' || v.s === 'confirmed') collected++
          else if (v.s === 'outdated') outdated++
          else if (v.s === 'unavailable') unavailable++
          else pending++
        })
      })
    })
  }
  const total = collected + outdated + unavailable + pending
  return { collected, outdated, unavailable, pending, total: total || 1 }
})

// D7 Tab
const selectedSession = ref<number | null>(null)
const sessionOptions = computed(() => sessions.value.map((s: any) => ({ label: s.name, value: s.id })))
const d7SubItems = ['满意度', '噪音程度', '发现效率', '信任度', '推荐意愿']
const d7Scores = ref<any[]>([])

async function loadD7Scores() {
  if (!selectedSession.value) { d7Scores.value = []; return }
  try {
    const { data: res } = await http.get(`/api/v1/d7/sessions/${selectedSession.value}/scores`)
    d7Scores.value = res.data
  } catch { d7Scores.value = [] }
}

watch(selectedSession, loadD7Scores)

const d7Averages = computed(() => {
  const scores = d7Scores.value
  if (scores.length === 0) return d7SubItems.map(() => 0)
  return d7SubItems.map((_, i) => {
    const key = `d7_${i + 1}`
    const sum = scores.reduce((acc: number, s: any) => acc + (s[key] as number), 0)
    return +(sum / scores.length).toFixed(2)
  })
})

const d7Columns: DataTableColumns = [
  { title: '受访者', key: 'respondentName', width: 80 },
  { title: '角色', key: 'respondentRole', width: 80 },
  ...d7SubItems.map((name, i) => ({
    title: name,
    key: `d7_${i + 1}`,
    width: 100,
    render: (row: any) => row[`d7_${i + 1}`],
  })),
]
</script>

<template>
  <div class="data-entry-page">
    <header class="page-header">
      <div>
        <h1>数据录入中心</h1>
        <p class="page-desc">指标实测值录入与 D7 主观打分管理</p>
      </div>
      <div class="header-controls">
        <n-select v-model:value="selectedGroup" :options="groupOptions" style="width: 220px" size="small" />
      </div>
    </header>

    <n-tabs v-model:value="activeTab" type="line" animated>
      <!-- Tab 1: 指标实测值矩阵 -->
      <n-tab-pane name="measured" tab="指标实测值">
        <div class="status-bar">
          <div class="status-item">
            <span class="status-dot" style="background: #10B981" />
            已采集 <span class="font-data">{{ statusCounts.collected }}</span>
          </div>
          <div class="status-item">
            <span class="status-dot" style="background: #F59E0B" />
            待更新 <span class="font-data">{{ statusCounts.outdated }}</span>
          </div>
          <div class="status-item">
            <span class="status-dot" style="background: #EF4444" />
            不可获取 <span class="font-data">{{ statusCounts.unavailable }}</span>
          </div>
          <div class="status-item">
            <span class="status-dot" style="background: #64748B" />
            待填 <span class="font-data">{{ statusCounts.pending }}</span>
          </div>
          <div class="status-item" style="margin-left: auto; display: flex; align-items: center; gap: 12px">
            <n-button size="small" type="primary" :loading="recalculating" :disabled="recalculating" @click="handleRecalculate">
              重算得分
            </n-button>
            <span>完成率 <span class="font-data">{{ ((statusCounts.collected / statusCounts.total) * 100).toFixed(0) }}%</span></span>
          </div>
        </div>

        <div class="matrix-wrapper">
          <table class="matrix-table">
            <thead>
              <tr>
                <th class="sticky-col">指标编码</th>
                <th class="sticky-col2">指标名称</th>
                <th class="meta-col">方向</th>
                <th class="meta-col">基线</th>
                <th v-for="name in productNames" :key="name" class="product-col">{{ name }}</th>
              </tr>
            </thead>
            <tbody>
              <template v-for="(group, gi) in (matrixData?.groups ?? [])" :key="group.dimension">
                <tr class="group-header-row">
                  <td :colspan="4 + productNames.length" class="group-header">{{ group.dimension }}</td>
                </tr>
                <tr v-for="(row, ri) in group.rows" :key="row.code">
                  <td class="sticky-col font-data">{{ row.code }}</td>
                  <td class="sticky-col2">{{ row.name }}</td>
                  <td class="meta-col">
                    <n-tag :type="row.direction === '正向' ? 'success' : 'warning'" size="tiny" :bordered="false">{{ row.direction === '正向' ? '↑' : '↓' }}</n-tag>
                  </td>
                  <td class="meta-col font-data">{{ row.baseline ?? '—' }}</td>
                  <td v-for="(val, vi) in row.values" :key="vi" class="value-cell">
                    <!-- 内联编辑模式（仅手动可编辑） -->
                    <div v-if="isEditing(gi, ri, vi)" class="cell-editing">
                      <n-input-number
                        v-model:value="editingValue"
                        size="small"
                        :show-button="false"
                        placeholder="输入值"
                        style="width: 90px"
                        autofocus
                        @keyup.enter="confirmEdit"
                        @keyup.escape="cancelEdit"
                      />
                      <n-button size="tiny" type="primary" @click="confirmEdit">✓</n-button>
                      <n-button size="tiny" @click="cancelEdit">✕</n-button>
                    </div>
                    <!-- Agent 采集的单元格：只读 -->
                    <div v-else-if="val.collector === 'agent'" class="cell-inner cell-agent">
                      <span class="font-data cell-value">{{ val.v ?? '—' }}</span>
                      <span v-if="val.score != null" class="cell-score font-data">{{ val.score }}</span>
                      <n-tag type="info" size="tiny" round style="font-size: 10px">Agent</n-tag>
                    </div>
                    <!-- 手动 / 待填单元格：可双击编辑 -->
                    <div v-else class="cell-inner cell-manual" @dblclick="val.s !== 'unavailable' && startEdit(gi, ri, vi, val.v)">
                      <span class="font-data cell-value">{{ val.v ?? '—' }}</span>
                      <span v-if="val.score != null" class="cell-score font-data">{{ val.score }}</span>
                      <n-tag :type="getStatusType(val.s)" size="tiny" round style="font-size: 10px">
                        {{ val.collector === '手动' ? '手动' : getStatusLabel(val.s) }}
                      </n-tag>
                    </div>
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>
      </n-tab-pane>

      <!-- Tab 2: D7 主观打分 -->
      <n-tab-pane name="d7" tab="D7 主观打分">
        <div class="d7-header">
          <n-select v-model:value="selectedSession" :options="sessionOptions" style="width: 200px" size="small" />
          <n-button size="small" type="primary" secondary @click="showSessionModal = true">新建访谈期次</n-button>
        </div>

        <n-data-table
          :columns="d7Columns"
          :data="d7Scores"
          :bordered="false"
          size="small"
          style="margin-bottom: 16px"
        />

        <n-card size="small" class="d7-summary">
          <div class="d7-summary-title">均值汇总（1-5 分制，等权平均）</div>
          <div class="d7-averages">
            <div v-for="(name, i) in d7SubItems" :key="name" class="d7-avg-item">
              <span class="d7-avg-label">{{ name }}</span>
              <span class="d7-avg-value font-data">{{ d7Averages[i].toFixed(2) }}</span>
            </div>
            <div class="d7-avg-item d7-avg-total">
              <span class="d7-avg-label">D7 转换得分</span>
              <span class="d7-avg-value font-data">
                {{ ((d7Averages.reduce((a, b) => a + b, 0) / d7Averages.length / 5) * 100).toFixed(1) }}
              </span>
            </div>
          </div>
        </n-card>
      </n-tab-pane>
    </n-tabs>

    <!-- 新建访谈期次弹窗 -->
    <n-modal v-model:show="showSessionModal" preset="card" title="新建访谈期次" style="width: 480px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="sessionForm">
        <n-form-item label="期次名称" required>
          <n-input v-model:value="sessionForm.name" placeholder="如：2026-Q2" />
        </n-form-item>
        <n-form-item label="开始日期">
          <n-date-picker v-model:value="sessionForm.startDate" type="date" style="width: 100%" />
        </n-form-item>
        <n-form-item label="结束日期">
          <n-date-picker v-model:value="sessionForm.endDate" type="date" style="width: 100%" />
        </n-form-item>
        <n-form-item label="参评产品">
          <n-select v-model:value="sessionForm.productIds" :options="productSelectOptions" multiple placeholder="请选择参评产品" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showSessionModal = false">取消</n-button>
          <n-button type="primary" @click="handleSessionSubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.data-entry-page {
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

.status-bar {
  display: flex;
  gap: 20px;
  align-items: center;
  padding: 10px 16px;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  margin-bottom: 16px;
  font-size: 13px;
  color: var(--text-secondary);
}

.status-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 6px;
}

.status-item .font-data {
  margin-left: 4px;
  color: var(--text-primary);
  font-weight: 500;
}

.matrix-wrapper {
  overflow: auto;
  max-height: calc(100vh - 320px);
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg-surface);
}

.matrix-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.matrix-table th {
  position: sticky;
  top: 0;
  background: var(--bg-elevated);
  padding: 10px 12px;
  text-align: left;
  font-weight: 500;
  color: var(--text-muted);
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
  z-index: 2;
}

.sticky-col {
  position: sticky;
  left: 0;
  background: var(--bg-surface);
  z-index: 1;
  min-width: 100px;
}

.sticky-col2 {
  position: sticky;
  left: 100px;
  background: var(--bg-surface);
  z-index: 1;
  min-width: 140px;
}

.matrix-table td {
  padding: 8px 12px;
  border-bottom: 1px solid rgba(30, 41, 59, 0.5);
  white-space: nowrap;
}

.group-header-row td {
  background: rgba(59, 130, 246, 0.05);
}

.group-header {
  font-weight: 600;
  font-size: 12px;
  color: var(--primary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.value-cell {
  min-width: 160px;
}

.cell-inner {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 4px;
  transition: background 0.15s;
}

.cell-manual:hover {
  background: rgba(59, 130, 246, 0.08);
}

.cell-agent {
  cursor: default;
  opacity: 0.85;
}

.cell-value {
  min-width: 50px;
}

.cell-editing {
  display: flex;
  align-items: center;
  gap: 4px;
}

.meta-col {
  min-width: 60px;
  text-align: center;
  color: var(--text-muted);
  font-size: 12px;
}

.cell-score {
  font-size: 11px;
  color: #10B981;
  margin-left: 2px;
}

.product-col {
  min-width: 180px;
}

.d7-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.d7-summary {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border) !important;
}

.d7-summary-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.d7-averages {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.d7-avg-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.d7-avg-label {
  font-size: 11px;
  color: var(--text-muted);
}

.d7-avg-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.d7-avg-total {
  padding-left: 20px;
  border-left: 1px solid var(--border);
}

.d7-avg-total .d7-avg-value {
  color: var(--primary);
}
</style>
