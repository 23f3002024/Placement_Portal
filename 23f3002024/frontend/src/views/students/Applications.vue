<template>
  <AppLayout>
    <div class="page-header d-flex align-items-center justify-content-between">
      <div>
        <h2>My Applications</h2>
        <p>Track the status of every drive you've applied to</p>
      </div>
      <button class="btn btn-outline-primary btn-sm" @click="exportCSV" :disabled="exporting">
        <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
        <i v-else class="bi bi-download me-1"></i>Export CSV
      </button>
    </div>

    <div v-if="exportMsg" class="pp-alert pp-alert-info mb-3">{{ exportMsg }}</div>

    <div v-if="loading" class="text-center py-5"><div class="pp-spinner mx-auto"></div></div>

    <div v-else-if="applications.length === 0" class="pp-card text-center py-5">
      <i class="bi bi-file-earmark-x" style="font-size:2rem; color:var(--brand-muted);"></i>
      <p class="mt-2" style="color:var(--brand-muted);">No applications yet. Browse drives to get started.</p>
      <router-link to="/student/drives" class="btn btn-primary btn-sm">Browse Drives</router-link>
    </div>

    <div v-else>
      <!-- Summary chips -->
      <div class="d-flex gap-2 mb-3 flex-wrap">
        <span v-for="(cnt, status) in statusCounts" :key="status" class="status-badge" :class="`badge-${status}`">
          {{ cnt }} {{ status }}
        </span>
      </div>

      <div class="pp-card">
        <table class="pp-table">
          <thead>
            <tr><th>Company</th><th>Job Title</th><th>Applied On</th><th>Status</th></tr>
          </thead>
          <tbody>
            <tr v-for="a in applications" :key="a.id">
              <td style="font-weight:500;">{{ a.company_name }}</td>
              <td>{{ a.job_title }}</td>
              <td style="font-size:0.85rem;">{{ formatDate(a.applied_at) }}</td>
              <td><StatusBadge :status="a.status" /></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const applications = ref([])
const loading      = ref(true)
const exporting    = ref(false)
const exportMsg    = ref('')

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' }) : '—'
}

const statusCounts = computed(() => {
  const counts = {}
  applications.value.forEach(a => {
    counts[a.status] = (counts[a.status] || 0) + 1
  })
  return counts
})

async function fetchApplications() {
  loading.value = true
  const { data } = await api.get('/student/applications')
  applications.value = data
  loading.value      = false
}

async function exportCSV() {
  exporting.value = true
  exportMsg.value = ''
  try {
    const response = await api.post('/student/export-applications', {}, { responseType: 'blob' })
    const contentType = response.headers['content-type'] || ''

    if (contentType.includes('text/csv')) {
      // Direct CSV download
      const blob = new Blob([response.data], { type: 'text/csv' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      const disposition = response.headers['content-disposition'] || ''
      const filenameMatch = disposition.match(/filename=(.+)/)
      link.download = filenameMatch ? filenameMatch[1] : 'applications.csv'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      exportMsg.value = 'CSV downloaded successfully!'
    } else {
      // Celery async response (JSON)
      const text = await response.data.text()
      const json = JSON.parse(text)
      exportMsg.value = json.message || 'Export started! You will receive an email when your CSV is ready.'
    }
  } catch (e) {
    if (e.response?.data instanceof Blob) {
      const text = await e.response.data.text()
      try {
        const json = JSON.parse(text)
        exportMsg.value = json.message || 'Export failed.'
      } catch {
        exportMsg.value = 'Export failed.'
      }
    } else {
      exportMsg.value = e.response?.data?.message || 'Export failed.'
    }
  } finally {
    exporting.value = false
  }
}

onMounted(fetchApplications)
</script>