<template>
  <div class="progress-chart">
    <div ref="chartContainer" class="chart-container"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts/core'
import {
  LineChart,
  BarChart,
  PieChart
} from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// Register ECharts components
echarts.use([
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  LineChart,
  BarChart,
  PieChart,
  CanvasRenderer
])

interface Props {
  period: 'week' | 'month' | 'year'
}

const props = defineProps<Props>()

const chartContainer = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

const initChart = () => {
  if (!chartContainer.value) return

  chartInstance = echarts.init(chartContainer.value)
  updateChart()

  // Handle resize
  const resizeObserver = new ResizeObserver(() => {
    chartInstance?.resize()
  })
  resizeObserver.observe(chartContainer.value)
}

const updateChart = () => {
  if (!chartInstance) return

  const option = getChartOption(props.period)
  chartInstance.setOption(option)
}

const getChartOption = (period: string) => {
  const data = getChartData(period)

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        crossStyle: {
          color: '#999'
        }
      },
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderWidth: 0,
      borderRadius: 8,
      boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      data: ['Study Time', 'Quiz Scores', 'Assignments'],
      top: 0,
      textStyle: {
        color: '#666'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: [
      {
        type: 'category',
        data: data.categories,
        axisPointer: {
          type: 'shadow'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        },
        axisLabel: {
          color: '#6b7280'
        }
      }
    ],
    yAxis: [
      {
        type: 'value',
        name: 'Hours',
        position: 'left',
        axisLabel: {
          formatter: '{value} h',
          color: '#6b7280'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#f3f4f6'
          }
        }
      },
      {
        type: 'value',
        name: 'Score',
        position: 'right',
        axisLabel: {
          formatter: '{value}%',
          color: '#6b7280'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        }
      }
    ],
    series: [
      {
        name: 'Study Time',
        type: 'bar',
        data: data.studyTime,
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#667eea' },
              { offset: 1, color: '#764ba2' }
            ]
          }
        }
      },
      {
        name: 'Quiz Scores',
        type: 'line',
        yAxisIndex: 1,
        data: data.quizScores,
        smooth: true,
        lineStyle: {
          color: '#4facfe',
          width: 3
        },
        itemStyle: {
          color: '#4facfe',
          borderWidth: 3,
          borderColor: '#fff'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(79, 172, 254, 0.3)' },
              { offset: 1, color: 'rgba(79, 172, 254, 0.1)' }
            ]
          }
        }
      },
      {
        name: 'Assignments',
        type: 'line',
        yAxisIndex: 1,
        data: data.assignments,
        smooth: true,
        lineStyle: {
          color: '#00f2fe',
          width: 3
        },
        itemStyle: {
          color: '#00f2fe',
          borderWidth: 3,
          borderColor: '#fff'
        }
      }
    ]
  }
}

const getChartData = (period: string) => {
  // Mock data based on period
  switch (period) {
    case 'week':
      return {
        categories: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        studyTime: [2.5, 3.2, 1.8, 2.9, 3.5, 1.5, 2.0],
        quizScores: [85, 92, 78, 88, 95, 82, 90],
        assignments: [90, 85, 88, 92, 95, 87, 89]
      }
    
    case 'month':
      return {
        categories: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        studyTime: [18.5, 22.3, 19.8, 21.2],
        quizScores: [86, 89, 91, 88],
        assignments: [88, 90, 85, 92]
      }
    
    case 'year':
      return {
        categories: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        studyTime: [75, 82, 78, 85, 88, 92, 85, 90, 87, 89, 91, 88],
        quizScores: [82, 84, 86, 88, 90, 87, 89, 91, 88, 90, 92, 89],
        assignments: [85, 87, 84, 89, 91, 88, 90, 92, 87, 89, 91, 90]
      }
    
    default:
      return {
        categories: [],
        studyTime: [],
        quizScores: [],
        assignments: []
      }
  }
}

watch(() => props.period, () => {
  updateChart()
})

onMounted(() => {
  initChart()
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
})
</script>

<style scoped>
.progress-chart {
  width: 100%;
  height: 100%;
}

.chart-container {
  width: 100%;
  height: 100%;
  min-height: 300px;
}
</style>