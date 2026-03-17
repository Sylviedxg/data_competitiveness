<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import type { DimensionScore } from '../../types'

const props = defineProps<{
  dimensionScores: DimensionScore[]
  productNames: string[]
}>()

const colors = ['#3B82F6', '#F59E0B', '#10B981', '#EF4444']

const option = computed(() => ({
  tooltip: { trigger: 'item' },
  legend: {
    bottom: 0,
    textStyle: { color: '#94A3B8', fontSize: 12 },
    data: props.productNames,
  },
  radar: {
    indicator: props.dimensionScores.map(d => ({
      name: d.dimensionName,
      max: 100,
    })),
    shape: 'polygon',
    radius: '65%',
    center: ['50%', '45%'],
    axisName: { color: '#94A3B8', fontSize: 11 },
    splitArea: { areaStyle: { color: ['rgba(59,130,246,0.02)', 'rgba(59,130,246,0.04)'] } },
    splitLine: { lineStyle: { color: '#1E293B' } },
    axisLine: { lineStyle: { color: '#1E293B' } },
  },
  series: [{
    type: 'radar',
    data: props.productNames.map((name, i) => ({
      name,
      value: props.dimensionScores.map(d => d.scores[name] ?? 0),
      lineStyle: { color: colors[i], width: 2 },
      areaStyle: { color: colors[i] + '20' },
      symbol: 'circle',
      symbolSize: 4,
      itemStyle: { color: colors[i] },
    })),
  }],
}))
</script>

<template>
  <v-chart :option="option" autoresize style="height: 100%; width: 100%" />
</template>
