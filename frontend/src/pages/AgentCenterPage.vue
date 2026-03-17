<script setup lang="ts">
import { ref, computed, h, onMounted } from 'vue'
import {
  NDataTable, NButton, NTag, NSpace, NSelect, NInput,
  NDrawer, NDrawerContent, NModal, NForm, NFormItem,
  NLog, NDescriptions, NDescriptionsItem, useMessage,
} from 'naive-ui'
import type { DataTableColumns, SelectOption } from 'naive-ui'
import http from '../utils/http'
import type { AgentTask } from '../types'

const message = useMessage()
const tasks = ref<AgentTask[]>([])

async function loadTasks() {
  try {
    const { data: res } = await http.get('/api/v1/agents/tasks')
    tasks.value = res.data
  } catch { message.error('加载任务失败') }
}

onMounted(loadTasks)

// 统计卡片
const stats = computed(() => ({
  total: tasks.value.length,
  running: tasks.value.filter(t => t.lastStatus === '运行中').length,
  success: tasks.value.filter(t => t.lastStatus === '成功').length,
  failed: tasks.value.filter(t => t.lastStatus === '失败').length,
}))

// 筛选
const statusFilter = ref<string | null>(null)
const agentTypeFilter = ref<string | null>(null)

const statusOptions: SelectOption[] = [
  { label: '全部状态', value: null as any },
  { label: '启用', value: '启用' },
  { label: '停用', value: '停用' },
]

const agentTypeOptions: SelectOption[] = [
  { label: '全部类型', value: null as any },
  { label: '爬虫', value: '爬虫' },
  { label: 'API', value: 'API' },
  { label: 'OSINT解析', value: 'OSINT解析' },
  { label: '基线监控', value: '基线监控' },
]

const filteredTasks = computed(() =>
  tasks.value.filter(t => {
    if (statusFilter.value && t.status !== statusFilter.value) return false
    if (agentTypeFilter.value && t.agentType !== agentTypeFilter.value) return false
    return true
  }),
)

const agentTypeColorMap: Record<string, string> = {
  '爬虫': 'warning',
  'API': 'info',
  'OSINT解析': 'success',
  '基线监控': 'default',
}

const columns: DataTableColumns<AgentTask> = [
  { title: '任务名', key: 'name', width: 160 },
  { title: '实体类型', key: 'entityTypeName', width: 80 },
  { title: '属性', key: 'attribute', width: 120 },
  { title: '数据源', key: 'datasourceName', width: 140 },
  {
    title: 'Agent 类型', key: 'agentType', width: 100,
    render: (row) => h(NTag, { type: agentTypeColorMap[row.agentType] as any || 'default', size: 'small', bordered: false }, () => row.agentType),
  },
  { title: '频率', key: 'frequency', width: 60 },
  { title: '触发', key: 'triggerMode', width: 60 },
  {
    title: '状态', key: 'status', width: 60,
    render: (row) => h(NTag, { type: row.status === '启用' ? 'success' : 'default', size: 'small' }, () => row.status),
  },
  {
    title: '最近执行', key: 'lastRunAt', width: 140,
    render: (row) => h('span', {}, [
      row.lastRunAt ?? '—',
      row.lastStatus ? h(NTag, {
        type: row.lastStatus === '成功' ? 'success' : row.lastStatus === '失败' ? 'error' : 'warning',
        size: 'tiny',
        style: 'margin-left: 6px',
      }, () => row.lastStatus) : null,
    ]),
  },
  {
    title: '操作', key: 'actions', width: 140,
    render: (row) => h(NSpace, { size: 'small' }, () => [
      h(NButton, { size: 'tiny', type: 'primary', secondary: true, onClick: () => handleTrigger(row) }, () => '执行'),
      h(NButton, { size: 'tiny', secondary: true, onClick: () => openLogDrawer(row) }, () => '日志'),
    ]),
  },
]

async function handleTrigger(task: AgentTask) {
  const t = tasks.value.find(t => t.id === task.id)
  if (t) {
    t.lastStatus = '运行中'
    message.info(`任务「${t.name}」已触发执行`)
    try {
      await http.post(`/api/v1/agents/tasks/${task.id}/run`)
      await loadTasks()
    } catch { message.error('执行失败') }
  }
}

// ---- 日志 Drawer ----
const logDrawerVisible = ref(false)
const logTask = ref<AgentTask | null>(null)

const logContent = ref('')
const logMeta = ref<any>(null)

async function openLogDrawer(task: AgentTask) {
  logTask.value = task
  logDrawerVisible.value = true
  try {
    const { data: res } = await http.get(`/api/v1/agents/tasks/${task.id}/logs`)
    const logs = res.data
    if (logs.length) {
      logMeta.value = logs[0]
      logContent.value = logs.map((l: any) =>
        `[${l.runAt}] ${l.status} | Records: ${l.recordsCollected} | Duration: ${l.durationMs}ms`
      ).join('\n')
    } else {
      logContent.value = '暂无日志'
      logMeta.value = null
    }
  } catch { logContent.value = '加载日志失败' }
}

// ---- 新建采集任务弹窗 ----
const showNewTaskModal = ref(false)
const taskForm = ref({
  name: '',
  agentType: '爬虫' as AgentTask['agentType'],
  entityTypeName: '',
  datasourceName: '',
  targetUrl: '',
  relatedIndicators: [] as string[],
  targetProducts: [] as string[],
})

const entityOptions = ref<SelectOption[]>([])
const dsOptions = ref<SelectOption[]>([])

async function loadOptions() {
  try {
    const [eRes, dRes] = await Promise.all([
      http.get('/api/v1/entities'),
      http.get('/api/v1/datasources'),
    ])
    entityOptions.value = eRes.data.data.map((e: any) => ({ label: e.name, value: e.name }))
    dsOptions.value = dRes.data.data.map((d: any) => ({ label: d.name, value: d.name }))
  } catch {}
}

onMounted(loadOptions)

async function handleTaskSubmit() {
  if (!taskForm.value.name.trim()) { message.warning('请输入任务名称'); return }
  try {
    await http.post('/api/v1/agents/tasks', {
      name: taskForm.value.name,
      agent_type: taskForm.value.agentType,
    })
    showNewTaskModal.value = false
    message.success('采集任务已创建')
    await loadTasks()
  } catch { message.error('创建失败') }
}

// ---- 保存推演方案弹窗 ----
const showSaveModal = ref(false)
const saveForm = ref({ name: '', description: '' })

async function handleSaveScenario() {
  if (!saveForm.value.name.trim()) { message.warning('请输入方案名称'); return }
  try {
    await http.post('/api/v1/simulation/snapshots', {
      name: saveForm.value.name,
      evaluation_group_id: 1,
      note: saveForm.value.description,
    })
    message.success(`推演方案「${saveForm.value.name}」已保存`)
    showSaveModal.value = false
  } catch { message.error('保存失败') }
}
</script>

<template>
  <div class="agent-page">
    <header class="page-header">
      <div>
        <h1>Agent 采集中心</h1>
        <p class="page-desc">自动化数据采集任务管理与日志查看</p>
      </div>
      <n-button type="primary" size="small" @click="showNewTaskModal = true">+ 新建采集任务</n-button>
    </header>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card card-base">
        <span class="stat-label">总任务数</span>
        <span class="stat-value font-data">{{ stats.total }}</span>
      </div>
      <div class="stat-card card-base">
        <span class="stat-label">运行中</span>
        <span class="stat-value font-data" style="color: #3B82F6">{{ stats.running }}</span>
      </div>
      <div class="stat-card card-base">
        <span class="stat-label">成功</span>
        <span class="stat-value font-data" style="color: #10B981">{{ stats.success }}</span>
      </div>
      <div class="stat-card card-base">
        <span class="stat-label">失败</span>
        <span class="stat-value font-data" style="color: #EF4444">{{ stats.failed }}</span>
      </div>
    </div>

    <!-- 筛选 -->
    <div class="filter-bar">
      <n-select v-model:value="statusFilter" :options="statusOptions" style="width: 140px" size="small" clearable placeholder="状态" />
      <n-select v-model:value="agentTypeFilter" :options="agentTypeOptions" style="width: 140px" size="small" clearable placeholder="Agent 类型" />
    </div>

    <!-- 任务列表 -->
    <n-data-table :columns="columns" :data="filteredTasks" :bordered="false" size="small" :pagination="false" />

    <!-- 日志 Drawer -->
    <n-drawer v-model:show="logDrawerVisible" :width="520" placement="right">
      <n-drawer-content v-if="logTask" :title="`${logTask.name} · 采集日志`" closable>
        <n-descriptions :column="2" label-placement="left" bordered size="small" style="margin-bottom: 16px">
          <n-descriptions-item label="采集条数">
            <span class="font-data">142,000</span>
          </n-descriptions-item>
          <n-descriptions-item label="平均响应时间">
            <span class="font-data">1.12s</span>
          </n-descriptions-item>
        </n-descriptions>

        <div class="log-section-title">日志输出</div>
        <n-log :log="logContent" :rows="14" language="log" style="margin-bottom: 16px" />

        <n-button type="primary" block @click="showSaveModal = true">保存为推演方案</n-button>
      </n-drawer-content>
    </n-drawer>

    <!-- 新建采集任务弹窗 -->
    <n-modal v-model:show="showNewTaskModal" preset="card" title="新建采集任务" style="width: 560px" :mask-closable="false">
      <n-form label-placement="left" label-width="100" :model="taskForm">
        <n-form-item label="任务名称" required>
          <n-input v-model:value="taskForm.name" placeholder="如：FR24航班跟踪" />
        </n-form-item>
        <n-form-item label="Agent 类型" required>
          <n-select v-model:value="taskForm.agentType" :options="[
            { label: '爬虫', value: '爬虫' },
            { label: 'API', value: 'API' },
            { label: 'OSINT解析', value: 'OSINT解析' },
            { label: '基线监控', value: '基线监控' },
          ]" />
        </n-form-item>
        <n-form-item label="目标实体">
          <n-select v-model:value="taskForm.entityTypeName" :options="entityOptions" placeholder="选择实体类型" clearable />
        </n-form-item>
        <n-form-item label="数据源">
          <n-select v-model:value="taskForm.datasourceName" :options="dsOptions" placeholder="选择数据源" clearable />
        </n-form-item>
        <n-form-item label="目标 URL">
          <n-input v-model:value="taskForm.targetUrl" placeholder="https://..." />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showNewTaskModal = false">取消</n-button>
          <n-button type="primary" @click="handleTaskSubmit">创建</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 保存推演方案弹窗 -->
    <n-modal v-model:show="showSaveModal" preset="card" title="保存推演方案" style="width: 440px" :mask-closable="false">
      <n-form label-placement="left" label-width="80" :model="saveForm">
        <n-form-item label="方案名称" required>
          <n-input v-model:value="saveForm.name" placeholder="如：Q1 采集方案" />
        </n-form-item>
        <n-form-item label="方案说明">
          <n-input v-model:value="saveForm.description" type="textarea" :rows="2" placeholder="可选" />
        </n-form-item>
        <n-form-item label="包含任务">
          <div class="readonly-tasks">
            <n-tag v-for="t in tasks" :key="t.id" size="small" :bordered="false" style="margin: 2px">{{ t.name }}</n-tag>
          </div>
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showSaveModal = false">取消</n-button>
          <n-button type="primary" @click="handleSaveScenario">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<style scoped>
.agent-page {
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

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 14px 16px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
}

.filter-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 12px;
}

.log-section-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.readonly-tasks {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
</style>
