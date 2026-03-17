<script setup lang="ts">
import { ref, computed, h, onMounted } from 'vue'
import {
  NDataTable, NButton, NTag, NCard, NSpace, NButtonGroup,
  NDrawer, NDrawerContent, NDescriptions, NDescriptionsItem, NProgress,
  NModal, NForm, NFormItem, NInput, NSelect, NUpload, NSpin, NDivider,
  useMessage,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import http from '../utils/http'
import type { DataSource } from '../types'

const message = useMessage()
const dataSources = ref<DataSource[]>([])

async function loadDatasources() {
  try {
    const { data: res } = await http.get('/api/v1/datasources')
    dataSources.value = res.data
  } catch { message.error('加载数据源失败') }
}

onMounted(loadDatasources)
const viewMode = ref<'list' | 'matrix'>('list')

// ---- Drawer ----
const drawerVisible = ref(false)
const selectedDs = ref<DataSource | null>(null)

function openDrawer(ds: DataSource) {
  selectedDs.value = ds
  drawerVisible.value = true
}

const mockDrawerExtra = computed(() => {
  if (!selectedDs.value) return null
  return {
    lastCollectedAt: '2026-03-14 06:30',
    successRate: selectedDs.value.accessStatus === '已接入' ? 96.5 : 0,
    relatedIndicators: selectedDs.value.entityTypeName === '航班'
      ? ['D1-1-1 日跟踪飞机架次', 'D1-1-2 ADS-B地面站接入数']
      : ['D1-2-1 日跟踪船只数量', 'D1-2-2 地理覆盖范围'],
  }
})

// ---- 新增弹窗 ----
const showNewModal = ref(false)
const newForm = ref({
  name: '', sourceType: '公开免费' as DataSource['sourceType'], url: '',
  entityTypeId: null as number | null, updateFrequency: '不定期',
  businessValueRating: 3, qualityRating: 3,
})
const entityOptions = ref<SelectOption[]>([])
const aiFilling = ref(false)
const aiFilled = ref(false)
const aiSuggested = ref({
  entityType: '',
  indicators: [] as string[],
  cost: '',
  frequency: '',
  quality: 3,
})

async function loadEntityOptions() {
  try {
    const { data: res } = await http.get('/api/v1/entities')
    entityOptions.value = res.data.map((e: any) => ({ label: `${e.name}（${e.domain}）`, value: e.id }))
  } catch { /* ignore */ }
}

onMounted(loadEntityOptions)

const sourceTypeOptions: SelectOption[] = [
  { label: '公开免费', value: '公开免费' },
  { label: '商业付费', value: '商业付费' },
  { label: '内部自建', value: '内部自建' },
  { label: '合作共享', value: '合作共享' },
]

const frequencyOptions: SelectOption[] = [
  { label: '实时', value: '实时' },
  { label: '每日', value: '每日' },
  { label: '每周', value: '每周' },
  { label: '每月', value: '每月' },
  { label: '每季度', value: '每季度' },
  { label: '不定期', value: '不定期' },
]

function handleAiFill() {
  if (!newForm.value.url.trim()) { message.warning('请先输入 URL'); return }
  aiFilling.value = true
  setTimeout(() => {
    newForm.value.name = newForm.value.name || 'AviationStack API'
    newForm.value.sourceType = '公开免费'
    aiSuggested.value = {
      entityType: '飞机、机场、航空公司',
      indicators: ['D1-1-1', 'D1-1-2', 'D1-1-3'],
      cost: '免费',
      frequency: '实时',
      quality: 4,
    }
    aiFilling.value = false
    aiFilled.value = true
    message.success('AI 已自动填充字段，请确认后提交')
  }, 1500)
}

function resetNewModal() {
  newForm.value = { name: '', sourceType: '公开免费', url: '', entityTypeId: null, updateFrequency: '不定期', businessValueRating: 3, qualityRating: 3 }
  aiFilling.value = false
  aiFilled.value = false
  aiSuggested.value = { entityType: '', indicators: [], cost: '', frequency: '', quality: 3 }
}

async function handleNewSubmit() {
  if (!newForm.value.name.trim()) { message.warning('请输入数据源名称'); return }
  try {
    await http.post('/api/v1/datasources', {
      name: newForm.value.name,
      url: newForm.value.url,
      source_type: newForm.value.sourceType,
      entity_type_id: newForm.value.entityTypeId,
      update_frequency: newForm.value.updateFrequency,
      business_value_rating: newForm.value.businessValueRating,
      quality_rating: newForm.value.qualityRating,
    })
    showNewModal.value = false
    resetNewModal()
    message.success('数据源已创建')
    await loadDatasources()
  } catch { message.error('创建失败') }
}

const columns: DataTableColumns<DataSource> = [
  { title: '名称', key: 'name', width: 160 },
  { title: 'URL', key: 'url', width: 200, ellipsis: { tooltip: true } },
  { title: '对应实体', key: 'entityTypeName', width: 100 },
  {
    title: '类型', key: 'sourceType', width: 100,
    render: (row) => h(NTag, { size: 'small', bordered: false }, () => row.sourceType),
  },
  {
    title: '接入状态', key: 'accessStatus', width: 100,
    render: (row) => {
      const map: Record<string, 'success' | 'warning' | 'error'> = { '已接入': 'success', '待接入': 'warning', '不可获取': 'error' }
      return h(NTag, { type: map[row.accessStatus], size: 'small' }, () => row.accessStatus)
    },
  },
  { title: '更新频率', key: 'updateFrequency', width: 80 },
  {
    title: '业务价值', key: 'businessValueRating', width: 80,
    render: (row) => '★'.repeat(row.businessValueRating) + '☆'.repeat(5 - row.businessValueRating),
  },
  {
    title: '质量评级', key: 'qualityRating', width: 80,
    render: (row) => '★'.repeat(row.qualityRating) + '☆'.repeat(5 - row.qualityRating),
  },
]

const stats = computed(() => {
  const total = dataSources.value.length
  const connected = dataSources.value.filter(d => d.accessStatus === '已接入').length
  const pending = dataSources.value.filter(d => d.accessStatus === '待接入').length
  const unavailable = dataSources.value.filter(d => d.accessStatus === '不可获取').length
  return { total, connected, pending, unavailable }
})
</script>

<template>
  <div class="datasources-page">
    <header class="page-header">
      <div>
        <h1>数据源台账</h1>
        <p class="page-desc">数据源注册管理与接入状态跟踪</p>
      </div>
      <div class="header-controls">
        <n-button type="primary" size="small" @click="showNewModal = true">+ 新增数据源</n-button>
        <n-button-group size="small">
          <n-button :type="viewMode === 'list' ? 'primary' : 'default'" @click="viewMode = 'list'">列表</n-button>
          <n-button :type="viewMode === 'matrix' ? 'primary' : 'default'" @click="viewMode = 'matrix'">矩阵</n-button>
        </n-button-group>
      </div>
    </header>

    <template v-if="viewMode === 'list'">
      <n-data-table
        :columns="columns"
        :data="dataSources"
        :bordered="false"
        size="small"
        :pagination="false"
        :row-props="(row: any) => ({ style: 'cursor: pointer', onClick: () => openDrawer(row) })"
      />
    </template>

    <template v-else>
      <div class="matrix-grid">
        <n-card v-for="ds in dataSources" :key="ds.id" size="small" class="ds-card" @click="openDrawer(ds)" style="cursor: pointer">
          <div class="ds-card-header">
            <span class="ds-card-name">{{ ds.name }}</span>
            <n-tag :type="ds.accessStatus === '已接入' ? 'success' : ds.accessStatus === '待接入' ? 'warning' : 'error'" size="tiny">
              {{ ds.accessStatus }}
            </n-tag>
          </div>
          <div class="ds-card-meta">
            <span>{{ ds.entityTypeName || '—' }}</span>
            <span>{{ ds.sourceType }}</span>
            <span>{{ ds.updateFrequency }}</span>
          </div>
          <div class="ds-card-rating">
            <span>业务价值 {{ '★'.repeat(ds.businessValueRating) }}</span>
            <span>数据质量 {{ '★'.repeat(ds.qualityRating) }}</span>
          </div>
        </n-card>
      </div>
    </template>

    <div class="stats-bar">
      <div class="stat-item">
        <span class="stat-label">数据源总数</span>
        <span class="stat-value font-data">{{ stats.total }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">已接入</span>
        <span class="stat-value font-data" style="color: #10B981">{{ stats.connected }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">待接入</span>
        <span class="stat-value font-data" style="color: #F59E0B">{{ stats.pending }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">不可获取</span>
        <span class="stat-value font-data" style="color: #EF4444">{{ stats.unavailable }}</span>
      </div>
    </div>

    <!-- 数据源详情 Drawer -->
    <n-drawer v-model:show="drawerVisible" :width="420" placement="right">
      <n-drawer-content v-if="selectedDs" :title="selectedDs.name" closable>
        <n-descriptions :column="1" label-placement="left" bordered size="small">
          <n-descriptions-item label="类型">
            <n-tag size="small" bordered>{{ selectedDs.sourceType }}</n-tag>
          </n-descriptions-item>
          <n-descriptions-item label="接入状态">
            <n-tag :type="selectedDs.accessStatus === '已接入' ? 'success' : 'warning'" size="small">{{ selectedDs.accessStatus }}</n-tag>
          </n-descriptions-item>
          <n-descriptions-item label="URL">
            <a :href="selectedDs.url" target="_blank" style="color: #3B82F6">{{ selectedDs.url }}</a>
          </n-descriptions-item>
          <n-descriptions-item label="对应实体">{{ selectedDs.entityTypeName || '—' }}</n-descriptions-item>
          <n-descriptions-item label="更新频率">{{ selectedDs.updateFrequency }}</n-descriptions-item>
          <n-descriptions-item label="业务价值">{{ '★'.repeat(selectedDs.businessValueRating) }}{{ '☆'.repeat(5 - selectedDs.businessValueRating) }}</n-descriptions-item>
          <n-descriptions-item label="数据质量">{{ '★'.repeat(selectedDs.qualityRating) }}{{ '☆'.repeat(5 - selectedDs.qualityRating) }}</n-descriptions-item>
        </n-descriptions>

        <template v-if="mockDrawerExtra">
          <div style="margin-top: 16px">
            <div class="drawer-section-title">采集信息</div>
            <n-descriptions :column="1" label-placement="left" bordered size="small">
              <n-descriptions-item label="最近采集时间">{{ mockDrawerExtra.lastCollectedAt }}</n-descriptions-item>
              <n-descriptions-item label="成功率">
                <div style="display: flex; align-items: center; gap: 8px; width: 100%">
                  <n-progress
                    :percentage="mockDrawerExtra.successRate"
                    :show-indicator="false"
                    :height="6"
                    :border-radius="3"
                    :color="mockDrawerExtra.successRate >= 90 ? '#10B981' : '#F59E0B'"
                    rail-color="#1E293B"
                    style="flex: 1"
                  />
                  <span class="font-data" style="font-size: 12px">{{ mockDrawerExtra.successRate }}%</span>
                </div>
              </n-descriptions-item>
            </n-descriptions>
          </div>

          <div style="margin-top: 16px">
            <div class="drawer-section-title">关联指标</div>
            <div class="related-indicators">
              <n-tag v-for="ind in mockDrawerExtra.relatedIndicators" :key="ind" size="small" :bordered="false" style="margin: 2px">
                {{ ind }}
              </n-tag>
            </div>
          </div>
        </template>
      </n-drawer-content>
    </n-drawer>

    <!-- 新增数据源弹窗 -->
    <n-modal v-model:show="showNewModal" preset="card" title="新增数据源" style="width: 520px" :mask-closable="false" @after-leave="resetNewModal">
      <div class="ai-fill-bar">
        <n-button size="small" type="info" :loading="aiFilling" :disabled="aiFilling" @click="handleAiFill">
          ✨ AI 辅助填充
        </n-button>
        <span class="ai-fill-hint">输入 URL 后点击，AI 自动识别并填充字段</span>
      </div>

      <n-form label-placement="left" label-width="80" :model="newForm">
        <n-form-item label="Base URL">
          <n-input v-model:value="newForm.url" placeholder="https://..." />
        </n-form-item>
        <n-form-item label="名称" required>
          <n-input v-model:value="newForm.name" placeholder="如：FlightRadar24" />
        </n-form-item>
        <n-form-item label="类型" required>
          <n-select v-model:value="newForm.sourceType" :options="sourceTypeOptions" />
        </n-form-item>
        <n-form-item label="对应实体">
          <n-select v-model:value="newForm.entityTypeId" :options="entityOptions" placeholder="选择关联实体" clearable />
        </n-form-item>
        <n-form-item label="更新频率">
          <n-select v-model:value="newForm.updateFrequency" :options="frequencyOptions" />
        </n-form-item>
        <n-form-item label="业务价值">
          <div class="rating-picker">
            <span v-for="i in 5" :key="'bv'+i" class="star-btn" :class="{ active: newForm.businessValueRating >= i }" @click="newForm.businessValueRating = i">★</span>
          </div>
        </n-form-item>
        <n-form-item label="质量评级">
          <div class="rating-picker">
            <span v-for="i in 5" :key="'qr'+i" class="star-btn" :class="{ active: newForm.qualityRating >= i }" @click="newForm.qualityRating = i">★</span>
          </div>
        </n-form-item>
      </n-form>

      <template v-if="aiFilled">
        <n-divider style="margin: 8px 0 12px">AI 识别结果（可编辑）</n-divider>
        <div class="ai-fill-results">
          <div class="ai-fill-row">
            <span class="ai-fill-label">覆盖实体类型</span>
            <span class="ai-fill-value">{{ aiSuggested.entityType }}</span>
          </div>
          <div class="ai-fill-row">
            <span class="ai-fill-label">关联指标</span>
            <div class="ai-fill-tags">
              <n-tag v-for="code in aiSuggested.indicators" :key="code" size="small" :bordered="false">{{ code }}</n-tag>
            </div>
          </div>
          <div class="ai-fill-row">
            <span class="ai-fill-label">采集成本</span>
            <n-tag size="small" type="success" :bordered="false">{{ aiSuggested.cost }}</n-tag>
          </div>
          <div class="ai-fill-row">
            <span class="ai-fill-label">更新频率</span>
            <span class="ai-fill-value">{{ aiSuggested.frequency }}</span>
          </div>
          <div class="ai-fill-row">
            <span class="ai-fill-label">可信度</span>
            <span class="ai-fill-value">{{ '★'.repeat(aiSuggested.quality) }}{{ '☆'.repeat(5 - aiSuggested.quality) }}</span>
          </div>
        </div>
      </template>

      <template v-if="aiFilling">
        <div class="ai-fill-loading">
          <n-spin size="small" />
          <span>AI 识别中...</span>
        </div>
      </template>

      <template #footer>
        <n-space justify="end">
          <n-button @click="showNewModal = false">取消</n-button>
          <n-button type="primary" @click="handleNewSubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.datasources-page {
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

.matrix-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.ds-card {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border) !important;
  transition: border-color 0.2s;
}

.ds-card:hover {
  border-color: #3B82F6 !important;
}

.ds-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.ds-card-name {
  font-weight: 600;
  font-size: 14px;
}

.ds-card-meta {
  display: flex;
  gap: 10px;
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.ds-card-rating {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--warning);
}

.stats-bar {
  display: flex;
  gap: 24px;
  margin-top: 20px;
  padding: 12px 16px;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 6px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
}

.drawer-section-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.related-indicators {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.ai-fill-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding: 10px 12px;
  background: rgba(6, 182, 212, 0.06);
  border: 1px solid rgba(6, 182, 212, 0.15);
  border-radius: 6px;
}

.ai-fill-hint {
  font-size: 12px;
  color: var(--text-muted);
}

.ai-fill-results {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ai-fill-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.ai-fill-label {
  font-size: 12px;
  color: var(--text-muted);
  width: 80px;
  flex-shrink: 0;
}

.ai-fill-value {
  font-size: 13px;
  color: var(--text-primary);
}

.ai-fill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.ai-fill-loading {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px 0;
  font-size: 13px;
  color: var(--text-muted);
}

.rating-picker {
  display: flex;
  gap: 4px;
}

.star-btn {
  font-size: 20px;
  cursor: pointer;
  color: #334155;
  transition: color 0.15s;
  user-select: none;
}

.star-btn.active {
  color: #F59E0B;
}

.star-btn:hover {
  color: #FBBF24;
}
</style>
