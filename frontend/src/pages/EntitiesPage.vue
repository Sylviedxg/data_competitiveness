<script setup lang="ts">
import { ref, computed, h, onMounted } from 'vue'
import {
  NDataTable, NSelect, NInput, NTag, NSpace, NButton, NTabs, NTabPane,
  NDescriptions, NDescriptionsItem, NModal, NForm, NFormItem, NDynamicTags,
  NEmpty, useMessage,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import http from '../utils/http'
import type { EntityType } from '../types'

const message = useMessage()

const entities = ref<EntityType[]>([])

async function loadEntities() {
  try {
    const { data: res } = await http.get('/api/v1/entities')
    entities.value = res.data
  } catch { message.error('加载实体失败') }
}

onMounted(loadEntities)
const domainFilter = ref<string | null>(null)
const priorityFilter = ref<string | null>(null)
const searchQuery = ref('')

const domainOptions: SelectOption[] = [
  { label: '全部数据域', value: null as any },
  { label: '航空域', value: '航空域' },
  { label: '海事域', value: '海事域' },
  { label: '电磁域', value: '电磁域' },
  { label: '知识图谱', value: '知识图谱' },
]

const priorityOptions: SelectOption[] = [
  { label: '全部优先级', value: null as any },
  { label: 'P0', value: 'P0' },
  { label: 'P1', value: 'P1' },
  { label: 'P2', value: 'P2' },
]

const filteredData = computed(() =>
  entities.value.filter(e => {
    if (domainFilter.value && e.domain !== domainFilter.value) return false
    if (priorityFilter.value && e.priority !== priorityFilter.value) return false
    if (searchQuery.value && !e.name.includes(searchQuery.value) && !e.code.includes(searchQuery.value)) return false
    return true
  }),
)

const selectedEntity = ref<EntityType | null>(null)
const detailTab = ref('overview')

async function handleRowClick(row: EntityType) {
  selectedEntity.value = row
  detailTab.value = 'overview'
  try {
    const { data: res } = await http.get(`/api/v1/entities/${row.id}`)
    entityDetail.value = res.data
  } catch { message.error('加载详情失败') }
}

function closeDetail() {
  selectedEntity.value = null
}

const entityDetail = ref<any>(null)

const entityRelations = computed(() => entityDetail.value?.relations ?? [])
const entityIndicators = computed(() => entityDetail.value?.indicators ?? [])

const columns: DataTableColumns<EntityType> = [
  { title: '编码', key: 'code', width: 100 },
  { title: '名称', key: 'name', width: 120 },
  { title: '数据域', key: 'domain', width: 100 },
  {
    title: '优先级', key: 'priority', width: 80,
    render: (row) => {
      const typeMap: Record<string, 'error' | 'warning' | 'info' | 'default'> = { P0: 'error', P1: 'warning', P2: 'info' }
      return h(NTag, { type: typeMap[row.priority] || 'default', size: 'small' }, () => row.priority)
    },
  },
  { title: '属性数', key: 'attributeCount', width: 80 },
  { title: '关联指标数', key: 'indicatorCount', width: 100 },
  { title: '版本', key: 'version', width: 60 },
]

const indicatorColumns: DataTableColumns = [
  { title: '指标编号', key: 'code', width: 120 },
  { title: '指标名称', key: 'name', width: 180 },
  { title: '度量方式', key: 'measurementMethod' },
  { title: '权重', key: 'weight', width: 80, render: (row: any) => `${(row.weight * 100).toFixed(0)}%` },
]

// ---- 新建实体类型弹窗 ----
const showNewEntityModal = ref(false)
const entityForm = ref({ name: '', domain: '航空域', priority: 'P1', description: '', attributes: [] as string[] })

const domainCreateOptions: SelectOption[] = [
  { label: '航空域', value: '航空域' },
  { label: '海事域', value: '海事域' },
  { label: '电磁域', value: '电磁域' },
  { label: '知识图谱', value: '知识图谱' },
]

const priorityCreateOptions: SelectOption[] = [
  { label: 'P0', value: 'P0' },
  { label: 'P1', value: 'P1' },
  { label: 'P2', value: 'P2' },
]

function openNewEntity() {
  entityForm.value = { name: '', domain: '航空域', priority: 'P1', description: '', attributes: [] }
  showNewEntityModal.value = true
}

async function handleEntitySubmit() {
  if (!entityForm.value.name.trim()) { message.warning('请输入实体名称'); return }
  try {
    await http.post('/api/v1/entities', {
      name: entityForm.value.name,
      domain: entityForm.value.domain,
      priority: entityForm.value.priority,
      attributes: entityForm.value.attributes,
    })
    showNewEntityModal.value = false
    message.success('实体类型已创建')
    await loadEntities()
  } catch { message.error('创建失败') }
}
</script>

<template>
  <div class="entities-page">
    <header class="page-header">
      <div>
        <h1>实体本体管理</h1>
        <p class="page-desc">管理 24 类实体类型定义及属性模板</p>
      </div>
      <n-button type="primary" size="small" @click="openNewEntity">+ 新建实体类型</n-button>
    </header>

    <template v-if="!selectedEntity">
      <div class="filter-bar">
        <n-select v-model:value="domainFilter" :options="domainOptions" style="width: 160px" size="small" clearable placeholder="数据域" />
        <n-select v-model:value="priorityFilter" :options="priorityOptions" style="width: 140px" size="small" clearable placeholder="优先级" />
        <n-input v-model:value="searchQuery" placeholder="搜索实体名称或编码" size="small" clearable style="width: 220px" />
      </div>

      <n-data-table
        :columns="columns"
        :data="filteredData"
        :bordered="false"
        size="small"
        :pagination="false"
        :row-props="(row: any) => ({ style: 'cursor: pointer', onClick: () => handleRowClick(row) })"
      />
    </template>

    <!-- 实体详情 -->
    <template v-else>
      <div class="detail-back">
        <n-button text @click="closeDetail">← 返回列表</n-button>
        <h2>{{ selectedEntity.name }}</h2>
        <n-tag size="small" :type="selectedEntity.priority === 'P0' ? 'error' : 'warning'">{{ selectedEntity.priority }}</n-tag>
        <n-tag size="small">{{ selectedEntity.domain }}</n-tag>
      </div>

      <n-tabs v-model:value="detailTab" type="line" animated>
        <n-tab-pane name="overview" tab="概览">
          <n-descriptions :column="2" label-placement="left" bordered size="small" style="max-width: 600px">
            <n-descriptions-item label="编码">{{ selectedEntity.code }}</n-descriptions-item>
            <n-descriptions-item label="数据域">{{ selectedEntity.domain }}</n-descriptions-item>
            <n-descriptions-item label="优先级">{{ selectedEntity.priority }}</n-descriptions-item>
            <n-descriptions-item label="版本">v{{ selectedEntity.version }}</n-descriptions-item>
            <n-descriptions-item label="属性数">{{ selectedEntity.attributeCount }}</n-descriptions-item>
            <n-descriptions-item label="关联指标数">{{ selectedEntity.indicatorCount }}</n-descriptions-item>
          </n-descriptions>
        </n-tab-pane>

        <n-tab-pane name="relations" tab="关系">
          <div v-if="entityRelations.length" class="relation-cards">
            <div v-for="rel in entityRelations" :key="rel.id" class="relation-card card-base">
              <div class="relation-card-name">{{ rel.name }} → {{ rel.targetName }}</div>
              <div class="relation-card-meta">
                <n-tag size="tiny">{{ rel.domain }}</n-tag>
              </div>
            </div>
          </div>
          <n-empty v-else description="暂无关联实体" />
        </n-tab-pane>

        <n-tab-pane name="indicators" tab="指标映射">
          <n-data-table
            v-if="entityIndicators.length"
            :columns="indicatorColumns"
            :data="entityIndicators"
            :bordered="false"
            size="small"
            :pagination="false"
          />
          <n-empty v-else description="暂无关联指标" />
        </n-tab-pane>
      </n-tabs>
    </template>

    <!-- 新建实体类型弹窗 -->
    <n-modal v-model:show="showNewEntityModal" preset="card" title="新建实体类型" style="width: 480px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="entityForm">
        <n-form-item label="实体名称" required>
          <n-input v-model:value="entityForm.name" placeholder="如：无人机" />
        </n-form-item>
        <n-form-item label="数据域" required>
          <n-select v-model:value="entityForm.domain" :options="domainCreateOptions" />
        </n-form-item>
        <n-form-item label="优先级">
          <n-select v-model:value="entityForm.priority" :options="priorityCreateOptions" />
        </n-form-item>
        <n-form-item label="说明">
          <n-input v-model:value="entityForm.description" type="textarea" :rows="2" placeholder="可选" />
        </n-form-item>
        <n-form-item label="预设属性标签">
          <n-dynamic-tags v-model:value="entityForm.attributes" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showNewEntityModal = false">取消</n-button>
          <n-button type="primary" @click="handleEntitySubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.entities-page {
  max-width: 1200px;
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

.filter-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.detail-back {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.detail-back h2 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.relation-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 12px;
}

.relation-card {
  cursor: default;
}

.relation-card-name {
  font-size: 15px;
  font-weight: 500;
  margin-bottom: 8px;
}

.relation-card-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-muted);
}
</style>
