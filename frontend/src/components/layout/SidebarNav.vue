<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { NTooltip, NIcon } from 'naive-ui'
import {
  GridOutline,
  FlaskOutline,
  CreateOutline,
  HardwareChipOutline,
  ListOutline,
  CubeOutline,
  ServerOutline,
  SettingsOutline,
} from '@vicons/ionicons5'

const route = useRoute()
const router = useRouter()

interface NavItem {
  key: string
  label: string
  icon: any
  path: string
  group: string
}

const navGroups = [
  {
    key: 'dashboard-group',
    label: '数据大盘',
    items: [
      { key: 'dashboard', label: '竞争力大盘', icon: GridOutline, path: '/dashboard', group: '数据大盘' },
    ],
  },
  {
    key: 'analysis-group',
    label: '分析',
    items: [
      { key: 'simulation', label: '模拟推演', icon: FlaskOutline, path: '/simulation', group: '分析' },
    ],
  },
  {
    key: 'ops-group',
    label: '数据运营',
    items: [
      { key: 'indicators', label: '指标体系', icon: ListOutline, path: '/indicators', group: '数据运营' },
      { key: 'entities', label: '实体本体', icon: CubeOutline, path: '/entities', group: '数据运营' },
      { key: 'datasources', label: '数据源', icon: ServerOutline, path: '/datasources', group: '数据运营' },
      { key: 'data-entry', label: '数据录入', icon: CreateOutline, path: '/data-entry', group: '数据运营' },
      { key: 'agent-center', label: 'Agent 采集', icon: HardwareChipOutline, path: '/agent-center', group: '数据运营' },
    ],
  },
  {
    key: 'settings-group',
    label: '系统设置',
    items: [
      { key: 'settings-products', label: '产品管理', icon: SettingsOutline, path: '/settings/products', group: '系统设置' },
    ],
  },
]

const currentPath = computed(() => route.path)

function navigate(path: string) {
  router.push(path)
}

function isActive(path: string) {
  return currentPath.value === path
}
</script>

<template>
  <nav class="sidebar">
    <div class="sidebar-logo" @click="navigate('/dashboard')">
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
        <rect width="28" height="28" rx="6" fill="#3B82F6" />
        <path d="M8 18L12 10L16 15L20 8" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </div>

    <template v-for="(group, gi) in navGroups" :key="group.key">
      <div v-if="gi > 0" class="sidebar-divider" />
      <n-tooltip v-for="item in group.items" :key="item.key" placement="right" :delay="300">
        <template #trigger>
          <div
            class="sidebar-item"
            :class="{ active: isActive(item.path) }"
            @click="navigate(item.path)"
          >
            <n-icon :size="20" :component="item.icon" />
          </div>
        </template>
        {{ item.label }}
      </n-tooltip>
    </template>
  </nav>
</template>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  width: 64px;
  background: var(--bg-nav);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 0;
  gap: 8px;
  z-index: 40;
  overflow-y: auto;
}

.sidebar-logo {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  margin-bottom: 4px;
}

.sidebar-divider {
  width: 32px;
  height: 1px;
  background: var(--border);
  margin: 4px 0;
}

.sidebar-item {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--text-muted);
  transition: all 0.15s ease;
}

.sidebar-item:hover {
  color: var(--text-secondary);
  background: rgba(255, 255, 255, 0.05);
}

.sidebar-item.active {
  color: var(--primary);
  background: rgba(59, 130, 246, 0.15);
}
</style>
