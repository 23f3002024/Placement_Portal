<template>
  <AppLayout>
    <div class="page-header">
      <h2>Placement Drives</h2>
      <p>Review and manage all placement drives</p>
    </div>

    <div class="pp-card mb-3">
      <select v-model="statusFilter" class="form-select" style="max-width:200px;" @change="fetchDrives">
        <option value="">All Statuses</option>
        <option>pending</option><option>approved</option><option>rejected</option><option>closed</option>
      </select>
    </div>

    <div class="pp-card">
      <div v-if="loading" class="text-center py-4"><div class="pp-spinner mx-auto"></div></div>
      <table v-else class="pp-table">
        <thead>
          <tr><th>Job Title</th><th>Company</th><th>Deadline</th><th>Applicants</th><th>Status</th><th>Actions</th></tr>
        </thead>
        <tbody>
          <tr v-for="d in drives" :key="d.id">
            <td>
              <div style="font-weight:600;">{{ d.job_title }}</div>
              <div style="font-size:0.78rem; color:var(--brand-muted);">{{ d.job_location }}</div>
            </td>
            <td>{{ d.company_name }}</td>
            <td style="font-size:0.85rem;">{{ formatDate(d.application_deadline) }}</td>
            <td>{{ d.applicant_count }}</td>
            <td><StatusBadge :status="d.status" /></td>
            <td>
              <div class="d-flex gap-1" v-if="d.status==='pending'">
                <button class="btn btn-sm btn-success" @click="act(d.id,'approve')">Approve</button>
                <button class="btn btn-sm btn-danger"  @click="act(d.id,'reject')">Reject</button>
              </div>
              <span v-else style="color:var(--brand-muted); font-size:0.8rem;">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const drives       = ref([])
const loading      = ref(false)
const statusFilter = ref('')

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' })
}

async function fetchDrives() {
  loading.value = true
  const params = statusFilter.value ? { status: statusFilter.value } : {}
  const { data } = await api.get('/admin/drives', { params })
  drives.value  = data
  loading.value = false
}

async function act(id, type) {
  await api.put(`/admin/drives/${id}/${type}`)
  fetchDrives()
}

onMounted(fetchDrives)
</script>