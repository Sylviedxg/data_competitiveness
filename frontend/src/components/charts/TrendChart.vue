<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import type { TrendPoint } from '../../types'

const props = defineProps<{
  data: TrendPoint[]
  productNames: string[]
}>()

const colors = ['#3B82F6', '#F59E0B', '#10B981', '#EF4444']

const option = computed(() => ({
  tooltip: { trigger: 'axis' },
  legend: {
    bottom: 0,
    textStyle: { color: '#94A3B8', fontSize: 12 },
    data: props.productNames,
  },
  grid: { left: 40, right: 20, top: 20, bottom: 40 },
  xAxis: {
    type: 'category',
    data: props.data.map(t => t.date),
    axisLabel: { color: '#94A3B8', fontSize: 11 },
    axisLine: { lineStyle: { color: '#1E293B' } },
  },
  yAxis: {
    type: 'value',
    min: 40,
    max: 100,
    axisLabel: { color: '#94A3B8', fontSize: 11 },
    splitLine: { lineStyle: { color: '#1E293B', type: 'dashed' } },
  },
  series: props.productNames.map((name, i) => ({
    name,
    type: 'line',
    data: props.data.map(t => t.values[name] ?? null),
    smooth: true,
    lineStyle: { color: colors[i], width: 2 },
    areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: colors[i] + '30' }, { offset: 1, color: colors[i] + '00' }] } },
    symbol: 'circle',
    symbolSize: 4,
    itemStyle: { color: colors[i] },
  })),
}))
</script>

<template>
  <v-chart :option="option" autoresize style="height: 100%; width: 100%" />
</template>
