<template>
  <AppLayout>
    <div class="page-header">
      <h2>Reports &amp; Statistics</h2>
      <p>Visualise placement activity across the institute</p>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="pp-spinner mx-auto"></div>
    </div>

    <template v-else>
      <!-- Summary Cards -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-lg-3" v-for="card in summaryCards" :key="card.label">
          <div class="stat-card" :style="`--accent-color:${card.color}`">
            <div class="stat-value">{{ card.value }}</div>
            <div class="stat-label">{{ card.label }}</div>
            <i :class="card.icon + ' stat-icon'"></i>
          </div>
        </div>
      </div>

      <!-- Charts Row 1 -->
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="chart-title">
              <i class="bi bi-pie-chart-fill text-accent me-2"></i>Application Status Breakdown
            </h5>
            <div class="chart-container">
              <Doughnut :data="statusChartData" :options="doughnutOptions" />
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="chart-title">
              <i class="bi bi-bar-chart-fill text-accent me-2"></i>Drives per Company
            </h5>
            <div class="chart-container">
              <Bar :data="drivesPerCompanyData" :options="barOptions" />
            </div>
          </div>
        </div>
      </div>

      <!-- Charts Row 2 -->
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="chart-title">
              <i class="bi bi-graph-up text-accent me-2"></i>Monthly Drives Trend (Last 6 Months)
            </h5>
            <div class="chart-container">
              <Line :data="monthlyTrendData" :options="lineOptions" />
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="chart-title">
              <i class="bi bi-trophy-fill text-accent me-2"></i>Top Companies by Selections
            </h5>
            <div class="chart-container" v-if="stats.top_companies_by_selections?.length">
              <Bar :data="topCompaniesData" :options="horizontalBarOptions" />
            </div>
            <div v-else style="color:var(--brand-muted); font-size:0.9rem; padding:2rem 0; text-align:center;">
              No selections recorded yet
            </div>
          </div>
        </div>
      </div>
    </template>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import api from '@/services/api'

import {
  Chart as ChartJS,
  ArcElement, Tooltip, Legend,
  BarElement, CategoryScale, LinearScale,
  PointElement, LineElement, Filler
} from 'chart.js'
import { Doughnut, Bar, Line } from 'vue-chartjs'

ChartJS.register(
  ArcElement, Tooltip, Legend,
  BarElement, CategoryScale, LinearScale,
  PointElement, LineElement, Filler
)

const loading  = ref(true)
const dash     = ref({})
const stats    = ref({})

async function fetchData() {
  loading.value = true
  const [dashRes, statsRes] = await Promise.all([
    api.get('/admin/dashboard'),
    api.get('/admin/stats'),
  ])
  dash.value  = dashRes.data
  stats.value = statsRes.data
  loading.value = false
}

onMounted(fetchData)

/* ── summary cards ── */
const summaryCards = computed(() => [
  { label: 'Total Students',    value: dash.value.total_students    || 0, icon: 'bi bi-mortarboard-fill', color: '#6366f1' },
  { label: 'Total Companies',   value: dash.value.total_companies   || 0, icon: 'bi bi-building',         color: '#06b6d4' },
  { label: 'Placement Drives',  value: dash.value.total_drives      || 0, icon: 'bi bi-briefcase-fill',   color: '#f59e0b' },
  { label: 'Students Selected', value: dash.value.total_selected    || 0, icon: 'bi bi-trophy-fill',      color: '#10b981' },
])

/* ── palette ── */
const palette = ['#6366f1','#06b6d4','#10b981','#f59e0b','#ef4444','#8b5cf6','#ec4899','#14b8a6','#f97316','#84cc16']
const statusColors = {
  applied:     '#6366f1',
  shortlisted: '#f59e0b',
  selected:    '#10b981',
  rejected:    '#ef4444',
}

/* ── 1. doughnut: application status ── */
const statusChartData = computed(() => {
  const breakdown = stats.value.application_status_breakdown || {}
  const labels = Object.keys(breakdown)
  const data   = Object.values(breakdown)
  return {
    labels,
    datasets: [{
      data,
      backgroundColor: labels.map(l => statusColors[l] || '#6366f1'),
      borderWidth: 2,
      borderColor: 'var(--brand-card-bg, #1e1e2e)',
    }]
  }
})
const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { position: 'bottom', labels: { color: '#a0a0b8', padding: 16, font: { size: 13 } } },
    tooltip: { backgroundColor: '#23233a', titleColor: '#e0e0f0', bodyColor: '#e0e0f0' },
  },
}

/* ── 2. bar: drives per company ── */
const drivesPerCompanyData = computed(() => {
  const items = stats.value.drives_per_company || []
  return {
    labels: items.map(i => i.company),
    datasets: [{
      label: 'Drives',
      data: items.map(i => i.drives),
      backgroundColor: items.map((_, idx) => palette[idx % palette.length]),
      borderRadius: 6,
    }]
  }
})
const barOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: { backgroundColor: '#23233a', titleColor: '#e0e0f0', bodyColor: '#e0e0f0' },
  },
  scales: {
    x: { ticks: { color: '#a0a0b8', font: { size: 11 } }, grid: { display: false } },
    y: { beginAtZero: true, ticks: { color: '#a0a0b8', stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.06)' } },
  },
}

/* ── 3. line: monthly trend ── */
const monthlyTrendData = computed(() => {
  const items = stats.value.monthly_trend || []
  return {
    labels: items.map(i => i.month),
    datasets: [{
      label: 'Drives Created',
      data: items.map(i => i.count),
      borderColor: '#6366f1',
      backgroundColor: 'rgba(99,102,241,0.15)',
      fill: true,
      tension: 0.4,
      pointRadius: 5,
      pointBackgroundColor: '#6366f1',
    }]
  }
})
const lineOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: { backgroundColor: '#23233a', titleColor: '#e0e0f0', bodyColor: '#e0e0f0' },
  },
  scales: {
    x: { ticks: { color: '#a0a0b8', font: { size: 11 } }, grid: { display: false } },
    y: { beginAtZero: true, ticks: { color: '#a0a0b8', stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.06)' } },
  },
}

/* ── 4. horizontal bar: top companies by selections ── */
const topCompaniesData = computed(() => {
  const items = stats.value.top_companies_by_selections || []
  return {
    labels: items.map(i => i.company),
    datasets: [{
      label: 'Students Selected',
      data: items.map(i => i.selections),
      backgroundColor: items.map((_, idx) => palette[idx % palette.length]),
      borderRadius: 6,
    }]
  }
})
const horizontalBarOptions = {
  responsive: true,
  maintainAspectRatio: false,
  indexAxis: 'y',
  plugins: {
    legend: { display: false },
    tooltip: { backgroundColor: '#23233a', titleColor: '#e0e0f0', bodyColor: '#e0e0f0' },
  },
  scales: {
    x: { beginAtZero: true, ticks: { color: '#a0a0b8', stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.06)' } },
    y: { ticks: { color: '#a0a0b8', font: { size: 11 } }, grid: { display: false } },
  },
}
</script>

<style scoped>
.chart-title {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 1rem;
}
.chart-container {
  position: relative;
  height: 280px;
}
</style>
