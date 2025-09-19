// Chart utilities for Harmoniz Web App using Chart.js

class ChartManager {
    constructor() {
        this.charts = new Map();
        this.defaultColors = {
            'positive-emotion': '#ff6b6b',
            'engagement': '#4ecdc4',
            'relationships': '#ffe66d', 
            'meaning': '#1a535c',
            'accomplishment': '#ff9f1c'
        };
    }

    // Destroy existing chart if it exists
    destroyChart(chartId) {
        if (this.charts.has(chartId)) {
            this.charts.get(chartId).destroy();
            this.charts.delete(chartId);
        }
    }

    // Create PERMA radar chart
    createPermaRadarChart(canvasId, data) {
        this.destroyChart(canvasId);
        
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;

        const chartData = {
            labels: ['积极情绪', '专注投入', '人际关系', '人生意义', '成就感'],
            datasets: [{
                label: 'PERMA分数',
                data: [
                    data.positiveEmotion || 0,
                    data.engagement || 0,
                    data.relationships || 0,
                    data.meaning || 0,
                    data.accomplishment || 0
                ],
                borderColor: '#4f46e5',
                backgroundColor: 'rgba(79, 70, 229, 0.1)',
                borderWidth: 3,
                pointBackgroundColor: '#4f46e5',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8,
                fill: true
            }]
        };

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: '#4f46e5',
                    borderWidth: 1,
                    cornerRadius: 8,
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${context.parsed.r}/10`;
                        }
                    }
                }
            },
            scales: {
                r: {
                    min: 0,
                    max: 10,
                    ticks: {
                        stepSize: 2,
                        showLabelBackdrop: false,
                        color: '#6b7280'
                    },
                    grid: {
                        color: '#e5e7eb'
                    },
                    angleLines: {
                        color: '#e5e7eb'
                    },
                    pointLabels: {
                        color: '#374151',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    }
                }
            },
            animation: {
                duration: 1000,
                easing: 'easeOutQuart'
            }
        };

        const chart = new Chart(ctx, {
            type: 'radar',
            data: chartData,
            options: options
        });

        this.charts.set(canvasId, chart);
        return chart;
    }

    // Create PERMA trend line chart
    createPermaTrendChart(canvasId, data) {
        this.destroyChart(canvasId);
        
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;

        const datasets = [
            {
                label: '积极情绪',
                data: data.positiveEmotion || [],
                borderColor: this.defaultColors['positive-emotion'],
                backgroundColor: ColorUtils.hexToRgba(this.defaultColors['positive-emotion'], 0.1),
                borderWidth: 3,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: false
            },
            {
                label: '专注投入',
                data: data.engagement || [],
                borderColor: this.defaultColors['engagement'],
                backgroundColor: ColorUtils.hexToRgba(this.defaultColors['engagement'], 0.1),
                borderWidth: 3,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: false
            },
            {
                label: '人际关系',
                data: data.relationships || [],
                borderColor: this.defaultColors['relationships'],
                backgroundColor: ColorUtils.hexToRgba(this.defaultColors['relationships'], 0.1),
                borderWidth: 3,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: false
            },
            {
                label: '人生意义',
                data: data.meaning || [],
                borderColor: this.defaultColors['meaning'],
                backgroundColor: ColorUtils.hexToRgba(this.defaultColors['meaning'], 0.1),
                borderWidth: 3,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: false
            },
            {
                label: '成就感',
                data: data.accomplishment || [],
                borderColor: this.defaultColors['accomplishment'],
                backgroundColor: ColorUtils.hexToRgba(this.defaultColors['accomplishment'], 0.1),
                borderWidth: 3,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: false
            }
        ];

        const chartData = {
            labels: data.labels || [],
            datasets: datasets
        };

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        boxWidth: 20,
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: '#4f46e5',
                    borderWidth: 1,
                    cornerRadius: 8,
                    callbacks: {
                        label: function(context) {
                            return `${context.dataset.label}: ${context.parsed.y}/10`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: '#f3f4f6'
                    },
                    ticks: {
                        color: '#6b7280'
                    }
                },
                y: {
                    min: 0,
                    max: 10,
                    grid: {
                        color: '#f3f4f6'
                    },
                    ticks: {
                        color: '#6b7280'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            },
            animation: {
                duration: 1000,
                easing: 'easeOutQuart'
            }
        };

        const chart = new Chart(ctx, {
            type: 'line',
            data: chartData,
            options: options
        });

        this.charts.set(canvasId, chart);
        return chart;
    }

    // Create activity chart for dashboard
    createActivityChart(canvasId, data) {
        this.destroyChart(canvasId);
        
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;

        const chartData = {
            labels: data.labels || [],
            datasets: [{
                label: 'PERMA总分',
                data: data.values || [],
                borderColor: '#4f46e5',
                backgroundColor: 'rgba(79, 70, 229, 0.1)',
                borderWidth: 3,
                pointRadius: 5,
                pointHoverRadius: 7,
                pointBackgroundColor: '#4f46e5',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                tension: 0.4,
                fill: true
            }]
        };

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: '#4f46e5',
                    borderWidth: 1,
                    cornerRadius: 8,
                    callbacks: {
                        label: function(context) {
                            return `总分: ${context.parsed.y}/50`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    ticks: {
                        color: '#6b7280'
                    }
                },
                y: {
                    min: 0,
                    max: 50,
                    grid: {
                        color: '#f3f4f6'
                    },
                    ticks: {
                        color: '#6b7280'
                    }
                }
            },
            animation: {
                duration: 800,
                easing: 'easeOutQuart'
            }
        };

        const chart = new Chart(ctx, {
            type: 'line',
            data: chartData,
            options: options
        });

        this.charts.set(canvasId, chart);
        return chart;
    }

    // Create progress donut chart
    createProgressChart(canvasId, current, target, color = '#4f46e5') {
        this.destroyChart(canvasId);
        
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;

        const percentage = Math.min(100, Math.round((current / target) * 100));

        const chartData = {
            datasets: [{
                data: [percentage, 100 - percentage],
                backgroundColor: [color, '#f3f4f6'],
                borderWidth: 0,
                cutout: '70%'
            }]
        };

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            },
            animation: {
                duration: 1000,
                easing: 'easeOutQuart'
            }
        };

        const chart = new Chart(ctx, {
            type: 'doughnut',
            data: chartData,
            options: options
        });

        this.charts.set(canvasId, chart);
        return chart;
    }

    // Generate mock trend data for demonstration
    generateMockTrendData() {
        const labels = [];
        const positiveEmotion = [];
        const engagement = [];
        const relationships = [];
        const meaning = [];
        const accomplishment = [];

        // Generate data for last 7 days
        for (let i = 6; i >= 0; i--) {
            const date = new Date();
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }));
            
            positiveEmotion.push(Math.floor(Math.random() * 4) + 6);
            engagement.push(Math.floor(Math.random() * 4) + 6);
            relationships.push(Math.floor(Math.random() * 4) + 6);
            meaning.push(Math.floor(Math.random() * 4) + 6);
            accomplishment.push(Math.floor(Math.random() * 4) + 6);
        }

        return {
            labels,
            positiveEmotion,
            engagement,
            relationships,
            meaning,
            accomplishment
        };
    }

    // Generate mock activity data for dashboard
    generateMockActivityData() {
        const labels = [];
        const values = [];

        // Generate data for last 7 days
        for (let i = 6; i >= 0; i--) {
            const date = new Date();
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }));
            values.push(Math.floor(Math.random() * 15) + 35); // 35-50 range
        }

        return { labels, values };
    }

    // Update chart data
    updateChart(chartId, newData) {
        const chart = this.charts.get(chartId);
        if (chart) {
            chart.data = newData;
            chart.update('active');
        }
    }

    // Destroy all charts
    destroyAll() {
        this.charts.forEach(chart => chart.destroy());
        this.charts.clear();
    }
}

// Create global chart manager instance
const chartManager = new ChartManager();