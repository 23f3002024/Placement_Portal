<template>
  <AppLayout>
    <div v-if="loading" class="text-center py-5"><div class="pp-spinner mx-auto"></div></div>

    <template v-else>
      <!-- Approval banner -->
      <div v-if="company?.approval_status !== 'approved'" class="pp-alert pp-alert-warning mb-4">
        <i class="bi bi-hourglass-split me-2"></i>
        Your company registration is <strong>{{ company?.approval_status }}</strong>.
        You can create placement drives only after admin approval.
      </div>

      <div class="page-header">
        <h2>{{ company?.company_name }}</h2>
        <p>{{ company?.industry }} · {{ company?.website }}</p>
      </div>

      <!-- Stats -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-md-3">
          <div class="stat-card" style="--accent-color: var(--brand-accent)">
            <div class="stat-value">{{ data.total_drives || 0 }}</div>
            <div class="stat-label">Total Drives</div>
            <i class="bi bi-briefcase-fill stat-icon"></i>
          </div>
        </div>
        <div class="col-6 col-md-3">
          <div class="stat-card" style="--accent-color: var(--brand-accent2)">
            <div class="stat-value">{{ data.approved_drives || 0 }}</div>
            <div class="stat-label">Approved Drives</div>
            <i class="bi bi-check-circle-fill stat-icon"></i>
          </div>
        </div>
        <div class="col-6 col-md-3">
          <div class="stat-card" style="--accent-color: var(--brand-warn)">
            <div class="stat-value">{{ totalApplicants }}</div>
            <div class="stat-label">Total Applicants</div>
            <i class="bi bi-people-fill stat-icon"></i>
          </div>
        </div>
      </div>

      <!-- Recent drives summary -->
      <div class="pp-card">
        <div class="d-flex align-items-center justify-content-between mb-3">
          <h5 style="margin:0; font-size:1rem;">Recent Drives</h5>
          <router-link to="/company/drives" class="btn btn-sm btn-outline-primary">View All</router-link>
        </div>
        <div v-if="!data.drives?.length" style="color:var(--brand-muted); font-size:0.9rem;">No drives created yet.</div>
        <table v-else class="pp-table">
          <thead><tr><th>Job Title</th><th>Status</th><th>Applicants</th><th>Deadline</th></tr></thead>
          <tbody>
            <tr v-for="d in data.drives?.slice(0,5)" :key="d.id">
              <td style="font-weight:500;">{{ d.job_title }}</td>
              <td><StatusBadge :status="d.status" /></td>
              <td>{{ d.applicant_count }}</td>
              <td style="font-size:0.85rem;">{{ formatDate(d.application_deadline) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const loading = ref(true)
const data    = ref({})
const company = computed(() => data.value.company)
const totalApplicants = computed(() => (data.value.drives || []).reduce((s, d) => s + d.applicant_count, 0))

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN', { day:'numeric', month:'short' }) : '—'
}

onMounted(async () => {
  const { data: d } = await api.get('/company/dashboard')
  data.value    = d
  loading.value = false
})
</script>