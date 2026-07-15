<template>
  <AppLayout>
    <div class="page-header">
      <h2>Applications</h2>
      <p>Review and manage student applications for your drives</p>
    </div>

    <!-- Drive selector -->
    <div class="pp-card mb-3">
      <div class="row g-2">
        <div class="col-md-5">
          <label class="form-label">Select Drive</label>
          <select v-model="selectedDrive" class="form-select" @change="fetchApplications">
            <option value="">— All Drives —</option>
            <option v-for="d in drives" :key="d.id" :value="d.id">{{ d.job_title }} ({{ d.status }})</option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">Filter by Status</label>
          <select v-model="statusFilter" class="form-select" @change="fetchApplications">
            <option value="">All</option>
            <option>applied</option><option>shortlisted</option><option>selected</option><option>rejected</option>
          </select>
        </div>
      </div>
    </div>

    <div class="pp-card">
      <div v-if="loading" class="text-center py-4"><div class="pp-spinner mx-auto"></div></div>
      <div v-else-if="!selectedDrive" style="color:var(--brand-muted); padding:1rem 0;">Select a drive to see applications.</div>
      <div v-else-if="applications.length === 0" style="color:var(--brand-muted); padding:1rem 0;">No applications yet for this drive.</div>
      <table v-else class="pp-table">
        <thead>
          <tr><th>Student</th><th>Branch / CGPA</th><th>Resume</th><th>Applied</th><th>Status</th><th>Actions</th></tr>
        </thead>
        <tbody>
          <tr v-for="a in applications" :key="a.id">
            <td>
              <div style="font-weight:600;">{{ a.student_name }}</div>
              <div style="font-size:0.78rem; color:var(--brand-muted);">{{ a.student_email }}</div>
            </td>
            <td style="font-size:0.85rem;">
              {{ a.student?.branch || '—' }} / {{ a.student?.cgpa || '—' }}
            </td>
            <td>
              <a
                v-if="a.student?.resume_filename"
                :href="`/api/company/resume/${a.student_id}`"
                target="_blank"
                class="btn btn-sm btn-outline-primary"
                style="font-size:0.75rem;"
              >
                <i class="bi bi-file-earmark-arrow-down me-1"></i>Resume
              </a>
              <span v-else style="font-size:0.8rem; color:var(--brand-muted);">—</span>
            </td>
            <td style="font-size:0.85rem;">{{ formatDate(a.applied_at) }}</td>
            <td><StatusBadge :status="a.status" /></td>
            <td>
              <select class="form-select form-select-sm" style="width:140px;" :value="a.status" @change="updateStatus(a.id, $event.target.value)">
                <option>applied</option>
                <option>shortlisted</option>
                <option>selected</option>
                <option>rejected</option>
              </select>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const route        = useRoute()
const drives       = ref([])
const applications = ref([])
const selectedDrive = ref(route.query.drive || '')
const statusFilter  = ref('')
const loading       = ref(false)

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN') : '—'
}

async function fetchDrives() {
  const { data } = await api.get('/company/drives')
  drives.value = data
}

async function fetchApplications() {
  if (!selectedDrive.value) return
  loading.value = true
  const params = statusFilter.value ? { status: statusFilter.value } : {}
  const { data } = await api.get(`/company/drives/${selectedDrive.value}/applications`, { params })
  applications.value = data
  loading.value      = false
}

async function updateStatus(appId, status) {
  await api.put(`/company/applications/${appId}/status`, { status })
  fetchApplications()
}

onMounted(async () => {
  await fetchDrives()
  if (selectedDrive.value) fetchApplications()
})
</script>