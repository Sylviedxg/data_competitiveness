<script setup lang="ts">
import { ref, computed, h, onMounted } from 'vue'
import {
  NTree, NDescriptions, NDescriptionsItem, NTag, NProgress, NDivider, NEmpty,
  NButton, NSpace, NModal, NForm, NFormItem, NInput, NInputNumber, NSelect,
  NRadioGroup, NRadio, NTimeline, NTimelineItem, NAlert, useMessage,
} from 'naive-ui'
import type { TreeOption, SelectOption } from 'naive-ui'
import http from '../utils/http'
import { formatPercent } from '../utils/format'
import type { IndicatorTreeNode } from '../types'

const message = useMessage()

const treeDataSource = ref<IndicatorTreeNode[]>([])

async function loadTree() {
  try {
    const { data: res } = await http.get('/api/v1/indicators/tree')
    treeDataSource.value = res.data
    if (!expandedKeys.value.length && res.data.length) {
      const first = res.data[0]
      expandedKeys.value = [first.key, ...(first.children?.map((c: any) => c.key) || [])]
      selectedKey.value = first.key
    }
  } catch { message.error('加载指标树失败') }
}

onMounted(loadTree)

const treeData = computed<TreeOption[]>(() => treeDataSource.value.map(toTreeOption))

function toTreeOption(node: IndicatorTreeNode): TreeOption {
  return {
    key: node.key,
    label: node.label,
    children: node.children?.map(toTreeOption),
    isLeaf: !node.children?.length,
    prefix: () => getNodeIcon(node.type),
  }
}

function getNodeIcon(type: string) {
  const icons: Record<string, string> = { dimension: '📊', subDimension: '📁', indicator: '📈' }
  return icons[type] || '📄'
}

const selectedKey = ref<string | null>(null)
const expandedKeys = ref<string[]>([])

const selectedNode = computed<IndicatorTreeNode | null>(() => {
  if (!selectedKey.value) return null
  return findNode(treeDataSource.value, selectedKey.value)
})

function findNode(nodes: IndicatorTreeNode[], key: string): IndicatorTreeNode | null {
  for (const n of nodes) {
    if (n.key === key) return n
    if (n.children) {
      const found = findNode(n.children, key)
      if (found) return found
    }
  }
  return null
}

function handleSelect(keys: string[]) {
  selectedKey.value = keys[0] || null
}

// ---- 权重校验 ----
const weightWarning = computed<string | null>(() => {
  const node = selectedNode.value
  if (!node?.children?.length) return null
  const sum = node.children.reduce((s, c) => s + c.weight, 0)
  const diff = Math.abs(sum - 1)
  if (diff > 0.001) return `子项权重之和为 ${formatPercent(sum)}，不等于 100%，请调整。`
  return null
})

// ---- 新建二级维度弹窗 ----
const showSubDimModal = ref(false)
const subDimForm = ref({ name: '', code: '', weight: 0, description: '' })

function openNewSubDim() {
  const parent = selectedNode.value
  if (!parent || parent.type !== 'dimension') return
  const count = (parent.children?.length ?? 0) + 1
  subDimForm.value = { name: '', code: `${parent.code}-${count}`, weight: 0, description: '' }
  showSubDimModal.value = true
}

async function handleSubDimSubmit() {
  if (!subDimForm.value.name.trim()) { message.warning('请输入维度名称'); return }
  const parent = selectedNode.value
  if (!parent) return
  const dimId = parseInt(parent.key.replace('dim-', ''))
  try {
    await http.post('/api/v1/indicators/dimensions', {
      dimension_id: dimId,
      code: subDimForm.value.code,
      name: subDimForm.value.name,
      description: subDimForm.value.description,
      weight: subDimForm.value.weight,
    })
    showSubDimModal.value = false
    message.success('二级维度已创建')
    await loadTree()
  } catch { message.error('创建失败') }
}

// ---- 新建三级指标弹窗 ----
const showIndicatorModal = ref(false)
const indicatorForm = ref({
  name: '', code: '', subDimKey: '', weight: 0,
  measurementMethod: '', direction: '正向' as '正向' | '反向',
  description: '', owner: '',
})

const subDimOptions = computed<SelectOption[]>(() => {
  const parent = selectedNode.value
  if (!parent) return []
  if (parent.type === 'dimension') {
    return (parent.children ?? []).filter(c => c.type === 'subDimension').map(c => ({ label: c.label, value: c.key }))
  }
  if (parent.type === 'subDimension') {
    return [{ label: parent.label, value: parent.key }]
  }
  return []
})

function openNewIndicator() {
  const node = selectedNode.value
  if (!node) return
  let parentSubDim: IndicatorTreeNode | null = null
  if (node.type === 'subDimension') parentSubDim = node
  else if (node.type === 'dimension' && node.children?.length) parentSubDim = node.children[0]
  if (!parentSubDim) { message.warning('请先创建二级维度'); return }

  const count = (parentSubDim.children?.length ?? 0) + 1
  indicatorForm.value = {
    name: '', code: `${parentSubDim.code}-${count}`, subDimKey: parentSubDim.key,
    weight: 0, measurementMethod: '', direction: '正向', description: '', owner: '',
  }
  showIndicatorModal.value = true
}

async function handleIndicatorSubmit() {
  if (!indicatorForm.value.name.trim()) { message.warning('请输入指标名称'); return }
  if (!indicatorForm.value.subDimKey) { message.warning('请选择所属二级维度'); return }
  const subDimId = parseInt(indicatorForm.value.subDimKey.replace('sd-', ''))
  try {
    await http.post('/api/v1/indicators', {
      sub_dimension_id: subDimId,
      code: indicatorForm.value.code,
      name: indicatorForm.value.name,
      description: indicatorForm.value.description,
      direction: indicatorForm.value.direction,
      weight: indicatorForm.value.weight,
      measurement_method: indicatorForm.value.measurementMethod,
      owner: indicatorForm.value.owner,
    })
    showIndicatorModal.value = false
    message.success('三级指标已创建')
    await loadTree()
  } catch { message.error('创建失败') }
}

// ---- 编辑二级维度弹窗 ----
const showEditSubDimModal = ref(false)
const editSubDimForm = ref({ name: '', description: '', weight: 0 })

function openEditSubDim() {
  const node = selectedNode.value
  if (!node || node.type !== 'subDimension') return
  editSubDimForm.value = {
    name: node.label,
    description: '',
    weight: node.weight,
  }
  showEditSubDimModal.value = true
}

async function handleEditSubDimSubmit() {
  if (!editSubDimForm.value.name.trim()) { message.warning('维度名称不能为空'); return }
  const node = selectedNode.value
  if (!node) return
  const sdId = parseInt(node.key.replace('sd-', ''))
  try {
    await http.put(`/api/v1/indicators/dimensions/${sdId}`, {
      name: editSubDimForm.value.name,
      description: editSubDimForm.value.description || undefined,
      weight: editSubDimForm.value.weight,
    })
    showEditSubDimModal.value = false
    message.success('二级维度已更新')
    await loadTree()
  } catch { message.error('更新失败') }
}

// ---- 编辑指标弹窗 ----
const showEditModal = ref(false)
const editForm = ref({
  name: '', description: '', direction: '正向' as '正向' | '逆向',
  weight: 0, measurementMethod: '', owner: '',
  // 新增计算相关字段
  normalizationMethod: 'A' as 'A' | 'B',
  ceilingValue: null as number | null,
  ceilingUnit: '',
  reverseBase: null as number | null,
})

// 归一化方式选项
const normMethodOptions = [
  { label: 'A - 绝对值归一化（有天花板）', value: 'A' },
  { label: 'B - 相对排名归一化（无天花板）', value: 'B' },
]

function openEditIndicator() {
  const node = selectedNode.value
  if (!node || node.type !== 'indicator' || !node.data) return
  editForm.value = {
    name: node.data.name,
    description: node.data.description || '',
    direction: node.data.direction as '正向' | '逆向',
    weight: node.data.weight,
    measurementMethod: node.data.measurementMethod || '',
    owner: node.data.owner || '',
    // 新增字段
    normalizationMethod: node.data.normalizationMethod || 'A',
    ceilingValue: node.data.ceilingValue ?? null,
    ceilingUnit: node.data.ceilingUnit || '',
    reverseBase: node.data.reverseBase ?? null,
  }
  showEditModal.value = true
}

async function handleEditSubmit() {
  if (!editForm.value.name.trim()) { message.warning('指标名称不能为空'); return }
  const node = selectedNode.value
  if (!node) return
  const indId = parseInt(node.key.replace('ind-', ''))
  try {
    await http.put(`/api/v1/indicators/${indId}`, {
      name: editForm.value.name,
      description: editForm.value.description,
      direction: editForm.value.direction,
      weight: editForm.value.weight,
      measurement_method: editForm.value.measurementMethod,
      owner: editForm.value.owner,
      // 新增字段
      normalization_method: editForm.value.normalizationMethod,
      ceiling_value: editForm.value.ceilingValue,
      ceiling_unit: editForm.value.ceilingUnit,
      reverse_base: editForm.value.reverseBase,
    })
    showEditModal.value = false
    message.success('指标已更新')
    await loadTree()
  } catch { message.error('更新失败') }
}

// ---- 编辑基线弹窗 ----
const showBaselineModal = ref(false)
const baselineForm = ref({
  baselineValue: 0,
  sourceName: '',
  sourceUrl: '',
  updateCycle: '年度',
  ceilingValue: null as number | null,
  dynamicBestValue: null as number | null,
  dynamicBestProductName: '',
  isDynamicBestActive: false,
})

const updateCycleOptions = [
  { label: '实时', value: '实时' },
  { label: '日度', value: '日度' },
  { label: '周度', value: '周度' },
  { label: '月度', value: '月度' },
  { label: '季度', value: '季度' },
  { label: '年度', value: '年度' },
]

function openEditBaseline() {
  const node = selectedNode.value
  if (!node || node.type !== 'indicator' || !node.data?.baseline) return
  const bl = node.data.baseline
  baselineForm.value = {
    baselineValue: bl.baselineValue ?? 0,
    sourceName: bl.sourceName || '',
    sourceUrl: bl.sourceUrl || '',
    updateCycle: bl.updateCycle || '年度',
    ceilingValue: bl.ceilingValue ?? null,
    dynamicBestValue: bl.dynamicBestValue ?? null,
    dynamicBestProductName: bl.dynamicBestProductName || '',
    isDynamicBestActive: bl.isDynamicBestActive ?? false,
  }
  showBaselineModal.value = true
}

async function handleBaselineSubmit() {
  const node = selectedNode.value
  if (!node) return
  const indId = parseInt(node.key.replace('ind-', ''))
  try {
    await http.put(`/api/v1/indicators/${indId}/baseline`, {
      baseline_value: baselineForm.value.baselineValue,
      source_name: baselineForm.value.sourceName,
      source_url: baselineForm.value.sourceUrl,
      update_cycle: baselineForm.value.updateCycle,
      ceiling_value: baselineForm.value.ceilingValue,
      dynamic_best_value: baselineForm.value.dynamicBestValue,
      dynamic_best_product_name: baselineForm.value.dynamicBestProductName,
      is_dynamic_best_active: baselineForm.value.isDynamicBestActive,
    })
    showBaselineModal.value = false
    message.success('基线配置已更新')
    await loadTree()
  } catch { message.error('更新失败') }
}

// ---- 变更历史弹窗 ----
const showHistoryModal = ref(false)
const historyItems = ref<any[]>([])

function formatDiff(diff: any): string {
  if (!diff) return ''
  if (diff.old && diff.new) {
    const changes: string[] = []
    for (const key of Object.keys(diff.new)) {
      if (diff.old[key] !== diff.new[key]) {
        changes.push(`${key}: ${diff.old[key]} → ${diff.new[key]}`)
      }
    }
    return changes.join('；') || '无变化'
  }
  if (diff.name) return `${diff.name}（${diff.code || ''}）权重 ${diff.weight ?? ''}`
  return JSON.stringify(diff)
}

async function openHistory() {
  try {
    const { data: res } = await http.get('/api/v1/indicators/changelog/all')
    historyItems.value = res.data
  } catch { historyItems.value = [] }
  showHistoryModal.value = true
}
</script>

<template>
  <div class="indicators-page">
    <header class="page-header">
      <div>
        <h1>指标体系管理</h1>
        <p class="page-desc">管理 D1-D7 三级指标结构、权重与基线配置</p>
      </div>
      <n-space>
        <n-button size="small" @click="openHistory">变更历史</n-button>
      </n-space>
    </header>

    <div class="indicators-layout">
      <div class="tree-panel card-base">
        <div class="tree-header">
          <span class="card-title">指标树</span>
        </div>
        <n-tree
          :data="treeData"
          block-line
          :selected-keys="selectedKey ? [selectedKey] : []"
          v-model:expanded-keys="expandedKeys"
          @update:selected-keys="handleSelect"
        />
      </div>

      <div class="detail-panel card-base">
        <template v-if="selectedNode">
          <div class="detail-header">
            <h2>{{ selectedNode.label }}</h2>
            <n-tag :type="selectedNode.type === 'indicator' ? 'info' : 'default'" size="small" round>
              {{ selectedNode.type === 'dimension' ? '一级维度' : selectedNode.type === 'subDimension' ? '二级维度' : '三级指标' }}
            </n-tag>
            <div style="flex: 1" />
            <n-space v-if="selectedNode.type === 'dimension'" size="small">
              <n-button size="tiny" type="primary" @click="openNewSubDim">+ 二级维度</n-button>
              <n-button size="tiny" @click="openNewIndicator">+ 三级指标</n-button>
            </n-space>
            <n-space v-else-if="selectedNode.type === 'subDimension'" size="small">
              <n-button size="tiny" @click="openEditSubDim">编辑维度</n-button>
              <n-button size="tiny" type="primary" @click="openNewIndicator">+ 三级指标</n-button>
            </n-space>
            <n-space v-else-if="selectedNode.type === 'indicator'" size="small">
              <n-button size="tiny" type="primary" @click="openEditIndicator">编辑指标</n-button>
            </n-space>
          </div>

          <!-- 权重不合规警告 -->
          <n-alert v-if="weightWarning" type="warning" :show-icon="true" style="margin-bottom: 12px">
            {{ weightWarning }}
          </n-alert>

          <n-descriptions :column="2" label-placement="left" bordered size="small" style="margin-bottom: 16px">
            <n-descriptions-item label="编码">{{ selectedNode.code }}</n-descriptions-item>
            <n-descriptions-item label="权重">{{ formatPercent(selectedNode.weight) }}</n-descriptions-item>
            <template v-if="selectedNode.data">
              <n-descriptions-item label="方向">
                <n-tag :type="selectedNode.data.direction === '正向' ? 'success' : 'warning'" size="tiny">{{ selectedNode.data.direction }}</n-tag>
              </n-descriptions-item>
              <n-descriptions-item label="归一化方式">
                <n-tag :type="selectedNode.data.normalizationMethod === 'A' ? 'info' : 'default'" size="tiny">
                  {{ selectedNode.data.normalizationMethod === 'A' ? '绝对值归一化' : '相对排名归一化' }}
                </n-tag>
              </n-descriptions-item>
              <n-descriptions-item v-if="selectedNode.data.normalizationMethod === 'A' && selectedNode.data.direction === '正向' && selectedNode.data.ceilingValue" label="天花板值">
                <span class="font-data">{{ selectedNode.data.ceilingValue }} {{ selectedNode.data.ceilingUnit }}</span>
              </n-descriptions-item>
              <n-descriptions-item v-if="selectedNode.data.normalizationMethod === 'A' && selectedNode.data.direction === '逆向' && selectedNode.data.reverseBase" label="反向基准值">
                <span class="font-data">{{ selectedNode.data.reverseBase }} {{ selectedNode.data.ceilingUnit }}</span>
              </n-descriptions-item>
              <n-descriptions-item label="负责人">{{ selectedNode.data.owner }}</n-descriptions-item>
              <n-descriptions-item label="度量方式" :span="2">{{ selectedNode.data.measurementMethod }}</n-descriptions-item>
              <n-descriptions-item label="描述" :span="2">{{ selectedNode.data.description }}</n-descriptions-item>
            </template>
          </n-descriptions>

          <!-- 基线配置（仅指标） -->
          <template v-if="selectedNode.data?.baseline">
            <n-divider style="margin: 12px 0" />
            <div class="card-title" style="display: flex; justify-content: space-between; align-items: center;">
              <span>基线配置</span>
              <n-button size="tiny" @click="openEditBaseline">编辑基线</n-button>
            </div>
            <n-descriptions :column="2" label-placement="left" bordered size="small">
              <n-descriptions-item label="行业基线值">
                <span class="font-data">{{ selectedNode.data.baseline.baselineValue }}</span>
              </n-descriptions-item>
              <n-descriptions-item label="基线来源">{{ selectedNode.data.baseline.sourceName }}</n-descriptions-item>
              <n-descriptions-item label="更新周期">{{ selectedNode.data.baseline.updateCycle }}</n-descriptions-item>
              <n-descriptions-item label="版本">{{ selectedNode.data.baseline.version }}</n-descriptions-item>
              <n-descriptions-item v-if="selectedNode.data.baseline.ceilingValue" label="理论天花板">
                <span class="font-data">{{ selectedNode.data.baseline.ceilingValue }}</span>
              </n-descriptions-item>
              <n-descriptions-item v-if="selectedNode.data.baseline.dynamicBestValue" label="动态最优">
                <span class="font-data">
                  {{ selectedNode.data.baseline.dynamicBestValue }}
                  ({{ selectedNode.data.baseline.dynamicBestProductName }})
                  <span v-if="selectedNode.data.baseline.isDynamicBestActive" style="color: #F59E0B">⚡ 已启用</span>
                </span>
              </n-descriptions-item>
            </n-descriptions>
          </template>

          <!-- 维度级别详情视图：选中一级维度时展示二级维度卡片+指标列表 -->
          <template v-if="selectedNode.type === 'dimension' && selectedNode.children?.length">
            <n-divider style="margin: 12px 0" />
            <div class="card-title">二级维度概览</div>
            <div class="subdim-cards">
              <div v-for="sub in selectedNode.children" :key="sub.key" class="subdim-card card-base" @click="selectedKey = sub.key">
                <div class="subdim-card-header">
                  <span class="subdim-card-name">{{ sub.label }}</span>
                  <span class="subdim-card-weight">{{ formatPercent(sub.weight) }}</span>
                </div>
                <div class="subdim-card-indicators">
                  <span v-if="sub.children?.length" class="subdim-indicator-count">{{ sub.children.length }} 个指标</span>
                  <span v-else class="subdim-indicator-empty">暂无指标</span>
                </div>
                <div v-if="sub.children?.length" class="subdim-indicator-list">
                  <div v-for="ind in sub.children" :key="ind.key" class="subdim-indicator-item">
                    <span>{{ ind.label }}</span>
                    <span class="font-data" style="color: var(--text-muted)">{{ formatPercent(ind.weight) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </template>

          <!-- 子项权重分配 -->
          <template v-if="selectedNode.children?.length && selectedNode.type !== 'dimension'">
            <n-divider style="margin: 12px 0" />
            <div class="card-title">子项权重分配</div>
            <div class="weight-list">
              <div v-for="child in selectedNode.children" :key="child.key" class="weight-item">
                <span class="weight-item-name">{{ child.label }}</span>
                <span class="weight-item-value font-data">{{ formatPercent(child.weight) }}</span>
                <n-progress
                  :percentage="child.weight * 100"
                  :show-indicator="false"
                  :height="4"
                  :border-radius="2"
                  color="#3B82F6"
                  rail-color="#1E293B"
                  style="flex: 1"
                />
              </div>
            </div>
          </template>
        </template>

        <n-empty v-else description="请在左侧选择一个指标节点" style="margin-top: 80px" />
      </div>
    </div>

    <!-- 新建二级维度弹窗 -->
    <n-modal v-model:show="showSubDimModal" preset="card" title="新建二级维度" style="width: 480px" :mask-closable="false">
      <n-form label-placement="left" label-width="80" :model="subDimForm">
        <n-form-item label="维度名称" required>
          <n-input v-model:value="subDimForm.name" placeholder="如：航空域覆盖" />
        </n-form-item>
        <n-form-item label="编号">
          <n-input v-model:value="subDimForm.code" placeholder="自动生成" />
        </n-form-item>
        <n-form-item label="权重" required>
          <n-input-number v-model:value="subDimForm.weight" :min="0" :max="1" :step="0.05" :precision="2" style="width: 100%" />
        </n-form-item>
        <n-form-item label="说明">
          <n-input v-model:value="subDimForm.description" type="textarea" :rows="2" placeholder="可选" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showSubDimModal = false">取消</n-button>
          <n-button type="primary" @click="handleSubDimSubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 新建三级指标弹窗 -->
    <n-modal v-model:show="showIndicatorModal" preset="card" title="新建三级指标" style="width: 560px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="indicatorForm">
        <n-form-item label="指标名称" required>
          <n-input v-model:value="indicatorForm.name" placeholder="如：日跟踪飞机架次" />
        </n-form-item>
        <n-form-item label="编号">
          <n-input v-model:value="indicatorForm.code" placeholder="自动生成" />
        </n-form-item>
        <n-form-item label="所属二级维度" required>
          <n-select v-model:value="indicatorForm.subDimKey" :options="subDimOptions" placeholder="请选择" />
        </n-form-item>
        <n-form-item label="权重" required>
          <n-input-number v-model:value="indicatorForm.weight" :min="0" :max="1" :step="0.05" :precision="2" style="width: 100%" />
        </n-form-item>
        <n-form-item label="度量方式">
          <n-input v-model:value="indicatorForm.measurementMethod" placeholder="如：日均跟踪飞机架次（去重）" />
        </n-form-item>
        <n-form-item label="方向">
          <n-radio-group v-model:value="indicatorForm.direction">
            <n-radio value="正向">正向</n-radio>
            <n-radio value="反向">反向</n-radio>
          </n-radio-group>
        </n-form-item>
        <n-form-item label="说明">
          <n-input v-model:value="indicatorForm.description" type="textarea" :rows="2" placeholder="可选" />
        </n-form-item>
        <n-form-item label="负责人">
          <n-input v-model:value="indicatorForm.owner" placeholder="如：陈磊" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showIndicatorModal = false">取消</n-button>
          <n-button type="primary" @click="handleIndicatorSubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 编辑二级维度弹窗 -->
    <n-modal v-model:show="showEditSubDimModal" preset="card" title="编辑二级维度" style="width: 480px" :mask-closable="false">
      <n-form label-placement="left" label-width="80" :model="editSubDimForm">
        <n-form-item label="维度名称" required>
          <n-input v-model:value="editSubDimForm.name" />
        </n-form-item>
        <n-form-item label="权重" required>
          <n-input-number v-model:value="editSubDimForm.weight" :min="0" :max="1" :step="0.05" :precision="2" style="width: 100%" />
        </n-form-item>
        <n-form-item label="说明">
          <n-input v-model:value="editSubDimForm.description" type="textarea" :rows="2" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showEditSubDimModal = false">取消</n-button>
          <n-button type="primary" @click="handleEditSubDimSubmit">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 编辑指标弹窗 -->
    <n-modal v-model:show="showEditModal" preset="card" title="编辑指标" style="width: 640px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="editForm">
        <n-form-item label="指标名称" required>
          <n-input v-model:value="editForm.name" />
        </n-form-item>
        <n-form-item label="权重" required>
          <n-input-number v-model:value="editForm.weight" :min="0" :max="1" :step="0.05" :precision="2" style="width: 100%" />
        </n-form-item>
        <n-form-item label="度量方式">
          <n-input v-model:value="editForm.measurementMethod" />
        </n-form-item>
        <n-form-item label="方向">
          <n-radio-group v-model:value="editForm.direction">
            <n-radio value="正向">正向</n-radio>
            <n-radio value="逆向">逆向</n-radio>
          </n-radio-group>
        </n-form-item>
        <n-divider style="margin: 12px 0">
          <span style="font-size: 12px; color: var(--text-muted)">计算配置</span>
        </n-divider>
        <n-form-item label="归一化方式">
          <n-select v-model:value="editForm.normalizationMethod" :options="normMethodOptions" />
        </n-form-item>
        <n-form-item v-if="editForm.normalizationMethod === 'A' && editForm.direction === '正向'" label="天花板值">
          <n-space>
            <n-input-number v-model:value="editForm.ceilingValue" :min="0" placeholder="满分对应的原始值" style="width: 180px" />
            <n-input v-model:value="editForm.ceilingUnit" placeholder="单位" style="width: 80px" />
          </n-space>
        </n-form-item>
        <n-form-item v-if="editForm.normalizationMethod === 'A' && editForm.direction === '逆向'" label="反向基准值">
          <n-space>
            <n-input-number v-model:value="editForm.reverseBase" :min="0" placeholder="得分为0的原始值" style="width: 180px" />
            <n-input v-model:value="editForm.ceilingUnit" placeholder="单位" style="width: 80px" />
          </n-space>
        </n-form-item>
        <n-alert v-if="editForm.normalizationMethod === 'B'" type="info" :show-icon="false" style="font-size: 12px">
          方式B：相对排名归一化，得分 = 实测值 / 组内最大值 × 100（正向）或 组内最小值 / 实测值 × 100（逆向）
        </n-alert>
        <n-divider style="margin: 12px 0" />
        <n-form-item label="说明">
          <n-input v-model:value="editForm.description" type="textarea" :rows="2" />
        </n-form-item>
        <n-form-item label="负责人">
          <n-input v-model:value="editForm.owner" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showEditModal = false">取消</n-button>
          <n-button type="primary" @click="handleEditSubmit">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 编辑基线弹窗 -->
    <n-modal v-model:show="showBaselineModal" preset="card" title="编辑基线配置" style="width: 560px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="baselineForm">
        <n-form-item label="行业基线值" required>
          <n-input-number v-model:value="baselineForm.baselineValue" :min="0" style="width: 100%" />
        </n-form-item>
        <n-form-item label="基线来源">
          <n-input v-model:value="baselineForm.sourceName" placeholder="如：行业报告、权威机构" />
        </n-form-item>
        <n-form-item label="来源链接">
          <n-input v-model:value="baselineForm.sourceUrl" placeholder="可选，填写来源URL" />
        </n-form-item>
        <n-form-item label="更新周期">
          <n-select v-model:value="baselineForm.updateCycle" :options="updateCycleOptions" />
        </n-form-item>
        <n-divider style="margin: 12px 0">
          <span style="font-size: 12px; color: var(--text-muted)">动态最优配置</span>
        </n-divider>
        <n-form-item label="动态最优值">
          <n-input-number v-model:value="baselineForm.dynamicBestValue" :min="0" placeholder="评估组内最优值" style="width: 100%" />
        </n-form-item>
        <n-form-item label="最优产品">
          <n-input v-model:value="baselineForm.dynamicBestProductName" placeholder="取得最优值的产品名称" />
        </n-form-item>
        <n-form-item label="启用动态最优">
          <n-radio-group v-model:value="baselineForm.isDynamicBestActive">
            <n-radio :value="true">是</n-radio>
            <n-radio :value="false">否</n-radio>
          </n-radio-group>
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showBaselineModal = false">取消</n-button>
          <n-button type="primary" @click="handleBaselineSubmit">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 变更历史弹窗 -->
    <n-modal v-model:show="showHistoryModal" preset="card" title="指标变更历史" style="width: 580px">
      <n-timeline v-if="historyItems.length">
        <n-timeline-item
          v-for="(item, idx) in historyItems"
          :key="item.id"
          :type="item.action === '创建' ? 'success' : 'info'"
        >
          <template #header>
            <n-space align="center" :size="6">
              <n-tag size="tiny" :type="item.action === '创建' ? 'success' : 'info'">{{ item.action }}</n-tag>
              <n-tag size="tiny" :bordered="false">{{ item.entityType }}</n-tag>
              <span style="font-size: 12px; color: var(--text-muted)">{{ item.operator }}</span>
            </n-space>
          </template>
          <div style="font-size: 12px; color: var(--text-secondary); margin-top: 4px; word-break: break-all;">
            {{ formatDiff(item.diff) }}
          </div>
          <template #footer>
            <span style="font-size: 11px; color: var(--text-muted)">{{ item.createdAt }}</span>
          </template>
        </n-timeline-item>
      </n-timeline>
      <n-empty v-else description="暂无变更记录" />
    </n-modal>
  </div>
</template>

<style scoped>
.indicators-page {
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

.indicators-layout {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 16px;
  height: calc(100vh - 130px);
}

.tree-panel {
  overflow-y: auto;
}

.tree-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.detail-panel {
  overflow-y: auto;
}

.card-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}

.detail-header h2 {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
}

.weight-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.weight-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.weight-item-name {
  min-width: 200px;
  font-size: 13px;
}

.weight-item-value {
  min-width: 40px;
  text-align: right;
  font-size: 13px;
  color: var(--text-secondary);
}

/* 维度级别详情视图 */
.subdim-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 12px;
}

.subdim-card {
  cursor: pointer;
  transition: border-color 0.2s;
}

.subdim-card:hover {
  border-color: #3B82F6;
}

.subdim-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.subdim-card-name {
  font-size: 14px;
  font-weight: 500;
}

.subdim-card-weight {
  font-size: 12px;
  color: #3B82F6;
  font-family: 'JetBrains Mono', monospace;
}

.subdim-card-indicators {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.subdim-indicator-empty {
  color: var(--text-muted);
  font-style: italic;
}

.subdim-indicator-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.subdim-indicator-item {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  padding: 2px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.subdim-indicator-item:last-child {
  border-bottom: none;
}
</style>
