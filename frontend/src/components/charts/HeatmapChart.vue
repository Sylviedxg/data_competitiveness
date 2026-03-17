<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import type { HeatmapCell } from '../../types'

const props = defineProps<{
  data: HeatmapCell[]
}>()

const products = computed(() => [...new Set(props.data.map(c => c.product))])
const dimensions = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']

function getScoreColor(score: number | null): string {
  if (score === null) return '#374151'
  if (score >= 80) return '#10B981'
  if (score >= 65) return '#34D399'
  if (score >= 50) return '#F59E0B'
  return '#F97316'
}

const option = computed(() => ({
  tooltip: {
    formatter: (p: any) => {
      const score = p.value[2]
      return `${products.value[p.value[1]]} × ${dimensions[p.value[0]]}<br/>得分: <b>${score < 0 ? '—' : score}</b>`
    },
  },
  grid: { left: 60, right: 20, top: 10, bottom: 10 },
  xAxis: {
    type: 'category',
    data: dimensions,
    position: 'top',
    splitArea: { show: false },
    axisLabel: { color: '#94A3B8', fontSize: 11, fontFamily: "'IBM Plex Sans', sans-serif" },
    axisLine: { show: false },
    axisTick: { show: false },
  },
  yAxis: {
    type: 'category',
    data: products.value,
    splitArea: { show: false },
    axisLabel: { color: '#94A3B8', fontSize: 11, fontFamily: "'IBM Plex Sans', sans-serif" },
    axisLine: { show: false },
    axisTick: { show: false },
    inverse: true,
  },
  visualMap: {
    show: false,
    min: -1,
    max: 100,
    inRange: {
      color: ['#374151', '#F97316', '#F59E0B', '#34D399', '#10B981'],
    },
  },
  series: [{
    type: 'heatmap',
    data: props.data.map(c => {
      const x = dimensions.indexOf(c.dimension)
      const y = products.value.indexOf(c.product)
      return { value: [x, y, c.score ?? -1], itemStyle: { color: getScoreColor(c.score) } }
    }),
    label: {
      show: true,
      formatter: (p: any) => p.value[2] < 0 ? '—' : p.value[2],
      color: '#F1F5F9',
      fontSize: 12,
      fontWeight: 500,
      fontFamily: "'JetBrains Mono', monospace",
    },
    itemStyle: { borderColor: '#0B1120', borderWidth: 2, borderRadius: 3 },
  }],
}))
</script>

<template>
  <v-chart :option="option" autoresize style="height: 100%; width: 100%" />
</template>
