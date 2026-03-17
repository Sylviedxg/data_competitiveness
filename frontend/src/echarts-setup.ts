import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { GaugeChart, RadarChart, HeatmapChart, LineChart } from 'echarts/charts'
import {
  TooltipComponent,
  LegendComponent,
  GridComponent,
  VisualMapComponent,
  TitleComponent,
} from 'echarts/components'

use([
  CanvasRenderer,
  GaugeChart,
  RadarChart,
  HeatmapChart,
  LineChart,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  VisualMapComponent,
  TitleComponent,
])
