<template>
  <AppLayout>
    <div class="page-header">
      <h2>Dashboard</h2>
      <p>Overview of placement activity across the institute</p>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="pp-spinner mx-auto"></div>
    </div>

    <template v-else>
      <!-- Stat Cards -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-lg-3" v-for="stat in stats" :key="stat.label">
          <div class="stat-card" :style="`--accent-color:${stat.color}`">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
            <i :class="stat.icon + ' stat-icon'"></i>
          </div>
        </div>
      </div>

      <!-- Pending Actions -->
      <div class="row g-3">
        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="mb-3" style="font-size:1rem;">
              <i class="bi bi-hourglass-split text-accent me-2"></i>Pending Company Approvals
            </h5>
            <div v-if="pendingCompanies.length === 0" style="color:var(--brand-muted); font-size:0.9rem;">
              No pending approvals
            </div>
            <div v-for="c in pendingCompanies" :key="c.id" class="d-flex align-items-center justify-content-between mb-2 pb-2" style="border-bottom:1px solid var(--brand-border)">
              <div>
                <div style="font-weight:500; font-size:0.9rem;">{{ c.company_name }}</div>
                <div style="font-size:0.78rem; color:var(--brand-muted);">{{ c.industry }}</div>
              </div>
              <div class="d-flex gap-1">
                <button class="btn btn-sm btn-success" @click="approveCompany(c.id)">Approve</button>
                <button class="btn btn-sm btn-danger"  @click="rejectCompany(c.id)">Reject</button>
              </div>
            </div>
          </div>
        </div>

        <div class="col-md-6">
          <div class="pp-card h-100">
            <h5 class="mb-3" style="font-size:1rem;">
              <i class="bi bi-briefcase text-accent me-2"></i>Pending Drive Approvals
            </h5>
            <div v-if="pendingDrives.length === 0" style="color:var(--brand-muted); font-size:0.9rem;">
              No pending drives
            </div>
            <div v-for="d in pendingDrives" :key="d.id" class="d-flex align-items-center justify-content-between mb-2 pb-2" style="border-bottom:1px solid var(--brand-border)">
              <div>
                <div style="font-weight:500; font-size:0.9rem;">{{ d.job_title }}</div>
                <div style="font-size:0.78rem; color:var(--brand-muted);">{{ d.company_name }}</div>
              </div>
              <div class="d-flex gap-1">
                <button class="btn btn-sm btn-success" @click="approveDrive(d.id)">Approve</button>
                <button class="btn btn-sm btn-danger"  @click="rejectDrive(d.id)">Reject</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import api from '@/services/api'

const loading         = ref(true)
const dashData        = ref({})
const pendingCompanies = ref([])
const pendingDrives   = ref([])

const stats = computed(() => [
  { label:'Total Students',    value: dashData.value.total_students    || 0, icon:'bi bi-mortarboard-fill', color:'var(--brand-accent)' },
  { label:'Total Companies',   value: dashData.value.total_companies   || 0, icon:'bi bi-building',         color:'var(--brand-accent2)' },
  { label:'Placement Drives',  value: dashData.value.total_drives      || 0, icon:'bi bi-briefcase-fill',   color:'var(--brand-warn)' },
  { label:'Students Selected', value: dashData.value.total_selected    || 0, icon:'bi bi-trophy-fill',      color:'var(--brand-accent2)' },
])

async function fetchAll() {
  loading.value = true
  const [dash, companies, drives] = await Promise.all([
    api.get('/admin/dashboard'),
    api.get('/admin/companies?status=pending'),
    api.get('/admin/drives?status=pending'),
  ])
  dashData.value        = dash.data
  pendingCompanies.value = companies.data
  pendingDrives.value   = drives.data
  loading.value = false
}

async function approveCompany(id) {
  await api.put(`/admin/companies/${id}/approve`)
  fetchAll()
}
async function rejectCompany(id) {
  await api.put(`/admin/companies/${id}/reject`)
  fetchAll()
}
async function approveDrive(id) {
  await api.put(`/admin/drives/${id}/approve`)
  fetchAll()
}
async function rejectDrive(id) {
  await api.put(`/admin/drives/${id}/reject`)
  fetchAll()
}

onMounted(fetchAll)
</script>