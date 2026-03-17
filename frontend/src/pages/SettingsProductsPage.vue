<script setup lang="ts">
import { ref, h, computed, onMounted } from 'vue'
import {
  NTabs, NTabPane, NDataTable, NButton, NSpace, NTag,
  NModal, NForm, NFormItem, NInput, NRadioGroup, NRadio,
  NSelect, useMessage, NPopconfirm,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import http from '../utils/http'
import { formatDate } from '../utils/format'
import type { Product, EvaluationGroup } from '../types'

const message = useMessage()
const activeTab = ref('products')

const products = ref<Product[]>([])
const groups = ref<EvaluationGroup[]>([])

async function loadProducts() {
  try {
    const { data: res } = await http.get('/api/v1/products')
    products.value = res.data
  } catch { message.error('加载产品失败') }
}

async function loadGroups() {
  try {
    const { data: res } = await http.get('/api/v1/evaluation-groups')
    groups.value = res.data
  } catch { message.error('加载评估组失败') }
}

onMounted(() => {
  loadProducts()
  loadGroups()
})

// ---- 产品弹窗 ----
const showProductModal = ref(false)
const editingProduct = ref<Product | null>(null)
const productForm = ref({ name: '', type: '己方' as '己方' | '竞品', description: '' })

function openNewProduct() {
  editingProduct.value = null
  productForm.value = { name: '', type: '己方', description: '' }
  showProductModal.value = true
}

function openEditProduct(row: Product) {
  editingProduct.value = row
  productForm.value = { name: row.name, type: row.type, description: row.description }
  showProductModal.value = true
}

async function handleProductSubmit() {
  if (!productForm.value.name.trim()) {
    message.warning('请输入产品名称')
    return
  }
  try {
    if (editingProduct.value) {
      await http.put(`/api/v1/products/${editingProduct.value.id}`, productForm.value)
      message.success('产品已更新')
    } else {
      await http.post('/api/v1/products', productForm.value)
      message.success('产品已创建')
    }
    showProductModal.value = false
    await loadProducts()
  } catch { message.error('操作失败') }
}

async function handleDeleteProduct(row: Product) {
  try {
    await http.delete(`/api/v1/products/${row.id}`)
    message.success('产品已删除')
    await loadProducts()
  } catch (err: any) {
    message.error(err?.response?.data?.error || '删除失败')
  }
}

const productColumns: DataTableColumns<Product> = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '产品名称', key: 'name', width: 150 },
  {
    title: '类型', key: 'type', width: 80,
    render: (row) => h(NTag, { type: row.type === '己方' ? 'info' : 'warning', size: 'small' }, () => row.type),
  },
  { title: '描述', key: 'description' },
  { title: '参与评估组数', key: 'evaluationGroupCount', width: 120 },
  { title: '更新时间', key: 'updatedAt', width: 120, render: (row) => formatDate(row.updatedAt) },
  {
    title: '操作', key: 'actions', width: 140,
    render: (row) => h(NSpace, { size: 'small' }, () => [
      h(NButton, { size: 'tiny', type: 'primary', secondary: true, onClick: () => openEditProduct(row) }, () => '编辑'),
      h(NPopconfirm, { onPositiveClick: () => handleDeleteProduct(row) }, {
        trigger: () => h(NButton, { size: 'tiny', type: 'error', secondary: true }, () => '删除'),
        default: () => `确定删除「${row.name}」？`,
      }),
    ]),
  },
]

// ---- 评估组弹窗 ----
const showGroupModal = ref(false)
const editingGroup = ref<EvaluationGroup | null>(null)
const groupForm = ref({ name: '', productIds: [] as number[] })

const productOptions = computed<SelectOption[]>(() =>
  products.value.map(p => ({ label: `${p.name}（${p.type}）`, value: p.id })),
)

const latestBaseline = computed(() => {
  const sorted = [...groups.value].sort((a, b) => b.baselineSnapshotId.localeCompare(a.baselineSnapshotId))
  return sorted[0]?.baselineSnapshotId ?? 'BL-2026-01-001'
})

function openNewGroup() {
  editingGroup.value = null
  groupForm.value = { name: '', productIds: [] }
  showGroupModal.value = true
}

function openEditGroup(row: EvaluationGroup) {
  editingGroup.value = row
  groupForm.value = { name: row.name, productIds: [...row.productIds] }
  showGroupModal.value = true
}

async function handleGroupSubmit() {
  if (!groupForm.value.name.trim()) {
    message.warning('请输入评估组名称')
    return
  }
  if (groupForm.value.productIds.length === 0) {
    message.warning('请选择至少一个产品')
    return
  }
  try {
    if (editingGroup.value) {
      await http.put(`/api/v1/evaluation-groups/${editingGroup.value.id}`, {
        name: groupForm.value.name,
        product_ids: groupForm.value.productIds,
      })
      message.success('评估组已更新')
    } else {
      await http.post('/api/v1/evaluation-groups', {
        name: groupForm.value.name,
        product_ids: groupForm.value.productIds,
        baseline_snapshot_id: latestBaseline.value,
      })
      message.success('评估组已创建')
    }
    showGroupModal.value = false
    await loadGroups()
  } catch { message.error('操作失败') }
}

async function handleArchiveGroup(row: EvaluationGroup) {
  try {
    await http.put(`/api/v1/evaluation-groups/${row.id}/archive`)
    message.success(row.isArchived ? '已取消归档' : '已归档')
    await loadGroups()
  } catch { message.error('操作失败') }
}

async function handleDeleteGroup(row: EvaluationGroup) {
  try {
    await http.delete(`/api/v1/evaluation-groups/${row.id}`)
    message.success('评估组已删除')
    await loadGroups()
  } catch { message.error('删除失败') }
}

const groupColumns: DataTableColumns<EvaluationGroup> = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '评估组名称', key: 'name', width: 200 },
  { title: '产品数', key: 'productIds', width: 80, render: (row) => row.productIds.length },
  { title: '基线快照', key: 'baselineSnapshotId', width: 160 },
  {
    title: '状态', key: 'status', width: 120,
    render: (row) => {
      const tags: any[] = []
      if (row.isDefault) tags.push(h(NTag, { type: 'info', size: 'small' }, () => '默认'))
      if (row.isArchived) tags.push(h(NTag, { type: 'default', size: 'small' }, () => '归档'))
      return h(NSpace, { size: 4 }, () => tags.length ? tags : [h(NTag, { type: 'success', size: 'small' }, () => '活跃')])
    },
  },
  { title: '创建时间', key: 'createdAt', width: 120, render: (row) => formatDate(row.createdAt) },
  {
    title: '操作', key: 'actions', width: 180,
    render: (row) => h(NSpace, { size: 'small' }, () => [
      h(NButton, { size: 'tiny', type: 'primary', secondary: true, onClick: () => openEditGroup(row) }, () => '编辑'),
      h(NButton, { size: 'tiny', secondary: true, onClick: () => handleArchiveGroup(row) }, () => row.isArchived ? '取消归档' : '归档'),
      h(NPopconfirm, { onPositiveClick: () => handleDeleteGroup(row) }, {
        trigger: () => h(NButton, { size: 'tiny', type: 'error', secondary: true }, () => '删除'),
        default: () => `确定删除「${row.name}」？`,
      }),
    ]),
  },
]
</script>

<template>
  <div class="settings-page">
    <header class="page-header">
      <div>
        <h1>产品与评估组管理</h1>
        <p class="page-desc">管理产品目录与评估组配置</p>
      </div>
    </header>

    <n-tabs v-model:value="activeTab" type="line" animated>
      <n-tab-pane name="products" tab="产品管理">
        <div class="tab-toolbar">
          <n-button type="primary" size="small" @click="openNewProduct">+ 新增产品</n-button>
        </div>
        <n-data-table
          :columns="productColumns"
          :data="products"
          :bordered="false"
          size="small"
          :pagination="false"
        />
      </n-tab-pane>

      <n-tab-pane name="groups" tab="评估组管理">
        <div class="tab-toolbar">
          <n-button type="primary" size="small" @click="openNewGroup">+ 新建评估组</n-button>
        </div>
        <n-data-table
          :columns="groupColumns"
          :data="groups"
          :bordered="false"
          size="small"
          :pagination="false"
        />
      </n-tab-pane>
    </n-tabs>

    <!-- 新建/编辑产品弹窗 -->
    <n-modal
      v-model:show="showProductModal"
      preset="card"
      :title="editingProduct ? '编辑产品' : '新建产品'"
      style="width: 480px"
      :mask-closable="false"
    >
      <n-form label-placement="left" label-width="80" :model="productForm">
        <n-form-item label="产品名称" required>
          <n-input v-model:value="productForm.name" placeholder="请输入产品名称" />
        </n-form-item>
        <n-form-item label="类型" required>
          <n-radio-group v-model:value="productForm.type">
            <n-radio value="己方">己方</n-radio>
            <n-radio value="竞品">竞品</n-radio>
          </n-radio-group>
        </n-form-item>
        <n-form-item label="简介">
          <n-input
            v-model:value="productForm.description"
            type="textarea"
            placeholder="请输入产品简介"
            :rows="3"
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showProductModal = false">取消</n-button>
          <n-button type="primary" @click="handleProductSubmit">
            {{ editingProduct ? '保存' : '创建' }}
          </n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 新建/编辑评估组弹窗 -->
    <n-modal
      v-model:show="showGroupModal"
      preset="card"
      :title="editingGroup ? '编辑评估组' : '新建评估组'"
      style="width: 520px"
      :mask-closable="false"
    >
      <n-form label-placement="left" label-width="100" :model="groupForm">
        <n-form-item label="评估组名称" required>
          <n-input v-model:value="groupForm.name" placeholder="请输入评估组名称" />
        </n-form-item>
        <n-form-item label="参与产品" required>
          <n-select
            v-model:value="groupForm.productIds"
            :options="productOptions"
            multiple
            placeholder="请选择参与产品"
          />
        </n-form-item>
        <n-form-item label="基线版本">
          <n-input :value="latestBaseline" disabled />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showGroupModal = false">取消</n-button>
          <n-button type="primary" @click="handleGroupSubmit">
            {{ editingGroup ? '保存' : '创建' }}
          </n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.settings-page {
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

.tab-toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 12px;
}
</style>
