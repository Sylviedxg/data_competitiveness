<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { getScoreColor, formatScore } from '../../utils/format'

const props = defineProps<{
  score: number
  label?: string
}>()

const option = computed(() => {
  const color = getScoreColor(props.score)
  return {
    series: [{
      type: 'gauge',
      startAngle: 220,
      endAngle: -40,
      min: 0,
      max: 100,
      radius: '90%',
      progress: { show: true, width: 12, roundCap: true, itemStyle: { color } },
      pointer: { show: false },
      axisLine: { lineStyle: { width: 12, color: [[1, '#1E293B']] } },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      detail: {
        valueAnimation: true,
        formatter: (v: number) => formatScore(v),
        fontSize: 28,
        fontFamily: "'JetBrains Mono', monospace",
        fontWeight: 700,
        color,
        offsetCenter: [0, '-5%'],
      },
      title: {
        show: !!props.label,
        offsetCenter: [0, '30%'],
        fontSize: 13,
        color: '#94A3B8',
      },
      data: [{ value: props.score, name: props.label || '' }],
    }],
  }
})
</script>

<template>
  <v-chart :option="option" autoresize style="height: 100%; width: 100%" />
</template>
