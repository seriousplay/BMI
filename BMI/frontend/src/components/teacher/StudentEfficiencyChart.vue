<template>
  <div class="efficiency-chart">
    <div ref="chartContainer" class="chart-container" :style="{ height: `${height}px` }"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import * as echarts from 'echarts/core'
import {
  LineChart,
  BarChart,
  ScatterChart,
  RadarChart
} from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  DataZoomComponent,
  ToolboxComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// Register ECharts components
echarts.use([
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  DataZoomComponent,
  ToolboxComponent,
  LineChart,
  BarChart,
  ScatterChart,
  RadarChart,
  CanvasRenderer
])

interface Props {
  studentId: string
  period: 'week' | 'month' | 'semester'
  height?: number
  chartType?: 'efficiency' | 'velocity' | 'retention' | 'comprehensive'
}

const props = withDefaults(defineProps<Props>(), {
  height: 400,
  chartType: 'comprehensive'
})

interface EfficiencyData {
  date: string
  efficiency_score: number
  learning_velocity: number
  retention_rate: number
  study_time: number
  goals_completed: number
  challenges_count: number
  peer_average: number
}

const chartContainer = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null
const loading = ref(false)
const chartData = ref<EfficiencyData[]>([])

const initChart = () => {
  if (!chartContainer.value) return

  chartInstance = echarts.init(chartContainer.value)
  chartInstance.showLoading('default', {
    text: '加载中...',
    color: '#3b82f6',
    textColor: '#1f2937',
    maskColor: 'rgba(255, 255, 255, 0.8)'
  })

  // Handle resize
  const resizeObserver = new ResizeObserver(() => {
    chartInstance?.resize()
  })
  resizeObserver.observe(chartContainer.value)
}

const loadChartData = async () => {
  if (!props.studentId) return
  
  loading.value = true
  
  try {
    const response = await fetch(
      `/api/students/${props.studentId}/efficiency-data?period=${props.period}&type=${props.chartType}`
    )
    
    if (!response.ok) {
      throw new Error('Failed to load efficiency data')
    }
    
    const data = await response.json()
    chartData.value = data.efficiency_data || []
    updateChart()
  } catch (error) {
    console.error('加载效率数据失败:', error)
    // 使用模拟数据
    chartData.value = generateMockData()
    updateChart()
  } finally {
    loading.value = false
  }
}

const generateMockData = (): EfficiencyData[] => {
  const data: EfficiencyData[] = []
  const now = new Date()
  const days = props.period === 'week' ? 7 : props.period === 'month' ? 30 : 90
  
  for (let i = days - 1; i >= 0; i--) {
    const date = new Date(now)
    date.setDate(date.getDate() - i)
    
    // 生成带趋势的模拟数据
    const progress = (days - i) / days
    const baseEfficiency = 0.6 + progress * 0.2 + Math.random() * 0.15
    const baseVelocity = 2 + progress * 1.5 + Math.random() * 0.8
    const baseRetention = 0.7 + progress * 0.15 + Math.random() * 0.1
    
    data.push({
      date: date.toISOString().split('T')[0],
      efficiency_score: Math.min(baseEfficiency, 1),
      learning_velocity: baseVelocity,
      retention_rate: Math.min(baseRetention, 1),
      study_time: 60 + Math.random() * 120, // 60-180分钟
      goals_completed: Math.floor(Math.random() * 5),
      challenges_count: Math.floor(Math.random() * 3),
      peer_average: 0.65 + Math.random() * 0.15
    })
  }
  
  return data
}

const updateChart = () => {
  if (!chartInstance || !chartData.value.length) return

  chartInstance.hideLoading()
  
  const option = getChartOption()
  chartInstance.setOption(option, true)
}

const getChartOption = () => {
  switch (props.chartType) {
    case 'efficiency':
      return getEfficiencyOption()
    case 'velocity':
      return getVelocityOption()
    case 'retention':
      return getRetentionOption()
    default:
      return getComprehensiveOption()
  }
}

const getComprehensiveOption = () => {
  const dates = chartData.value.map(d => {
    const date = new Date(d.date)
    return `${date.getMonth() + 1}/${date.getDate()}`
  })
  
  return {
    title: {
      text: '学习效率综合分析',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold',
        color: '#1f2937'
      },
      left: 'center',
      top: 10
    },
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
      },
      formatter: (params: any[]) => {
        let tooltip = `<div style="font-weight: bold; margin-bottom: 8px;">${params[0].axisValue}</div>`
        
        params.forEach(param => {
          const value = param.data
          let formattedValue = value
          
          if (param.seriesName.includes('效率') || param.seriesName.includes('保持率')) {
            formattedValue = `${(value * 100).toFixed(1)}%`
          } else if (param.seriesName.includes('速度')) {
            formattedValue = `${value.toFixed(1)} 概念/小时`
          } else if (param.seriesName.includes('时间')) {
            formattedValue = `${Math.round(value)} 分钟`
          }
          
          tooltip += `
            <div style="display: flex; align-items: center; margin: 4px 0;">
              <span style="display: inline-block; width: 10px; height: 10px; border-radius: 50%; background-color: ${param.color}; margin-right: 8px;"></span>
              <span style="flex: 1;">${param.seriesName}</span>
              <span style="font-weight: bold; color: ${param.color};">${formattedValue}</span>
            </div>
          `
        })
        
        return tooltip
      }
    },
    legend: {
      data: ['学习效率', '学习速度', '知识保持率', '同龄人平均', '学习时长'],
      top: 40,
      textStyle: {
        color: '#666'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    toolbox: {
      feature: {
        dataZoom: {
          yAxisIndex: 'none'
        },
        restore: {},
        saveAsImage: {
          title: '保存图片'
        }
      },
      right: 20,
      top: 15
    },
    xAxis: [
      {
        type: 'category',
        data: dates,
        axisPointer: {
          type: 'shadow'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        },
        axisLabel: {
          color: '#6b7280',
          rotate: props.period === 'semester' ? 45 : 0
        }
      }
    ],
    yAxis: [
      {
        type: 'value',
        name: '效率/保持率 (%)',
        position: 'left',
        min: 0,
        max: 100,
        axisLabel: {
          formatter: '{value}%',
          color: '#6b7280'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#f3f4f6',
            type: 'dashed'
          }
        }
      },
      {
        type: 'value',
        name: '速度 (概念/h) / 时长 (h)',
        position: 'right',
        min: 0,
        axisLabel: {
          color: '#6b7280'
        },
        axisLine: {
          lineStyle: {
            color: '#e5e7eb'
          }
        },
        splitLine: {
          show: false
        }
      }
    ],
    dataZoom: props.period === 'semester' ? [
      {
        type: 'inside',
        start: 70,
        end: 100
      },
      {
        start: 70,
        end: 100,
        height: 30,
        bottom: 30
      }
    ] : undefined,
    series: [
      {
        name: '学习效率',
        type: 'line',
        yAxisIndex: 0,
        data: chartData.value.map(d => (d.efficiency_score * 100).toFixed(1)),
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: {
          color: '#3b82f6',
          width: 3
        },
        itemStyle: {
          color: '#3b82f6',
          borderWidth: 2,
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
              { offset: 0, color: 'rgba(59, 130, 246, 0.3)' },
              { offset: 1, color: 'rgba(59, 130, 246, 0.1)' }
            ]
          }
        }
      },
      {
        name: '知识保持率',
        type: 'line',
        yAxisIndex: 0,
        data: chartData.value.map(d => (d.retention_rate * 100).toFixed(1)),
        smooth: true,
        symbol: 'diamond',
        symbolSize: 6,
        lineStyle: {
          color: '#10b981',
          width: 2
        },
        itemStyle: {
          color: '#10b981',
          borderWidth: 2,
          borderColor: '#fff'
        }
      },
      {
        name: '同龄人平均',
        type: 'line',
        yAxisIndex: 0,
        data: chartData.value.map(d => (d.peer_average * 100).toFixed(1)),
        smooth: true,
        symbol: 'none',
        lineStyle: {
          color: '#94a3b8',
          width: 2,
          type: 'dashed'
        },
        itemStyle: {
          color: '#94a3b8'
        }
      },
      {
        name: '学习速度',
        type: 'bar',
        yAxisIndex: 1,
        data: chartData.value.map(d => d.learning_velocity.toFixed(1)),
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(251, 191, 36, 0.8)' },
              { offset: 1, color: 'rgba(251, 191, 36, 0.4)' }
            ]
          },
          borderRadius: [2, 2, 0, 0]
        }
      },
      {
        name: '学习时长',
        type: 'line',
        yAxisIndex: 1,
        data: chartData.value.map(d => (d.study_time / 60).toFixed(1)),
        smooth: true,
        symbol: 'triangle',
        symbolSize: 5,
        lineStyle: {
          color: '#8b5cf6',
          width: 2
        },
        itemStyle: {
          color: '#8b5cf6'
        }
      }
    ]
  }
}

const getEfficiencyOption = () => {
  const dates = chartData.value.map(d => {
    const date = new Date(d.date)
    return `${date.getMonth() + 1}/${date.getDate()}`
  })
  
  const efficiencyData = chartData.value.map(d => d.efficiency_score * 100)
  const peerData = chartData.value.map(d => d.peer_average * 100)
  
  return {
    title: {
      text: '学习效率趋势',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold',
        color: '#1f2937'
      },
      left: 'center',
      top: 10
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderWidth: 0,
      borderRadius: 8,
      boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      data: ['个人效率', '同龄人平均', '效率目标'],
      top: 40
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      },
      axisLabel: {
        color: '#6b7280'
      }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        color: '#6b7280'
      },
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f3f4f6',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '个人效率',
        type: 'line',
        data: efficiencyData,
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          color: '#3b82f6',
          width: 4
        },
        itemStyle: {
          color: '#3b82f6',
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
              { offset: 0, color: 'rgba(59, 130, 246, 0.4)' },
              { offset: 1, color: 'rgba(59, 130, 246, 0.1)' }
            ]
          }
        }
      },
      {
        name: '同龄人平均',
        type: 'line',
        data: peerData,
        smooth: true,
        symbol: 'none',
        lineStyle: {
          color: '#94a3b8',
          width: 2,
          type: 'dashed'
        }
      },
      {
        name: '效率目标',
        type: 'line',
        data: new Array(dates.length).fill(80),
        symbol: 'none',
        lineStyle: {
          color: '#10b981',
          width: 2,
          type: 'dotted'
        }
      }
    ]
  }
}

const getVelocityOption = () => {
  const dates = chartData.value.map(d => {
    const date = new Date(d.date)
    return `${date.getMonth() + 1}/${date.getDate()}`
  })
  
  return {
    title: {
      text: '学习速度分析',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold',
        color: '#1f2937'
      },
      left: 'center',
      top: 10
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderWidth: 0,
      borderRadius: 8,
      boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      data: ['学习速度', '目标完成数'],
      top: 40
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates
    },
    yAxis: [
      {
        type: 'value',
        name: '概念/小时',
        position: 'left',
        axisLabel: {
          formatter: '{value}',
          color: '#6b7280'
        }
      },
      {
        type: 'value',
        name: '完成数',
        position: 'right',
        axisLabel: {
          formatter: '{value}',
          color: '#6b7280'
        }
      }
    ],
    series: [
      {
        name: '学习速度',
        type: 'line',
        yAxisIndex: 0,
        data: chartData.value.map(d => d.learning_velocity),
        smooth: true,
        lineStyle: {
          color: '#f59e0b',
          width: 3
        },
        itemStyle: {
          color: '#f59e0b'
        },
        areaStyle: {
          color: 'rgba(245, 158, 11, 0.2)'
        }
      },
      {
        name: '目标完成数',
        type: 'bar',
        yAxisIndex: 1,
        data: chartData.value.map(d => d.goals_completed),
        itemStyle: {
          color: '#8b5cf6',
          borderRadius: [2, 2, 0, 0]
        }
      }
    ]
  }
}

const getRetentionOption = () => {
  const dates = chartData.value.map(d => {
    const date = new Date(d.date)
    return `${date.getMonth() + 1}/${date.getDate()}`
  })
  
  return {
    title: {
      text: '知识保持率分析',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold',
        color: '#1f2937'
      },
      left: 'center',
      top: 10
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderWidth: 0,
      borderRadius: 8,
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      data: ['知识保持率', '理想保持率'],
      top: 40
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        color: '#6b7280'
      }
    },
    series: [
      {
        name: '知识保持率',
        type: 'line',
        data: chartData.value.map(d => (d.retention_rate * 100).toFixed(1)),
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: {
          color: '#10b981',
          width: 3
        },
        itemStyle: {
          color: '#10b981'
        },
        areaStyle: {
          color: 'rgba(16, 185, 129, 0.2)'
        }
      },
      {
        name: '理想保持率',
        type: 'line',
        data: new Array(dates.length).fill(85),
        symbol: 'none',
        lineStyle: {
          color: '#6b7280',
          width: 2,
          type: 'dashed'
        }
      }
    ]
  }
}

// 监听器
watch(() => [props.studentId, props.period, props.chartType], () => {
  if (props.studentId) {
    loadChartData()
  }
}, { immediate: true })

// 生命周期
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
.efficiency-chart {
  width: 100%;
  height: 100%;
}

.chart-container {
  width: 100%;
  background: #ffffff;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

/* 确保图表在容器中正确渲染 */
.chart-container > div {
  border-radius: 8px;
}
</style>