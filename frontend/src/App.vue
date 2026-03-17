<script setup lang="ts">
import { darkTheme } from 'naive-ui'
import { useRoute } from 'vue-router'
import { computed } from 'vue'
import AppLayout from './components/layout/AppLayout.vue'

const route = useRoute()
const isLoginPage = computed(() => route.path === '/login')

const themeOverrides = {
  common: {
    primaryColor: '#3B82F6',
    primaryColorHover: '#2563EB',
    primaryColorPressed: '#1D4ED8',
    bodyColor: '#0B1120',
    cardColor: '#111827',
    modalColor: '#1F2937',
    popoverColor: '#1F2937',
    tableHeaderColor: '#1F2937',
    inputColor: '#1F2937',
    actionColor: '#1F2937',
    borderColor: '#1E293B',
    dividerColor: '#1E293B',
    textColorBase: '#F1F5F9',
    textColor1: '#F1F5F9',
    textColor2: '#94A3B8',
    textColor3: '#64748B',
    borderRadius: '6px',
    fontFamily: "'IBM Plex Sans', -apple-system, sans-serif",
    fontFamilyMono: "'JetBrains Mono', monospace",
    fontSize: '14px',
  },
}
</script>

<template>
  <n-config-provider :theme="darkTheme" :theme-overrides="themeOverrides">
    <n-message-provider>
      <n-dialog-provider>
        <template v-if="isLoginPage">
          <router-view />
        </template>
        <template v-else>
          <AppLayout>
            <router-view />
          </AppLayout>
        </template>
      </n-dialog-provider>
    </n-message-provider>
  </n-config-provider>
</template>
