<template>
  <AppLayout>
    <div class="page-header">
      <h2>Browse Drives</h2>
      <p>Explore open placement drives and apply</p>
    </div>

    <!-- Search -->
    <div class="pp-card mb-3">
      <div class="row g-2 align-items-end">
        <div class="col-md-6">
          <label class="form-label">Search</label>
          <input v-model="search" class="form-control" placeholder="Job title or description..." @input="fetchDrives" />
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="pp-spinner mx-auto"></div></div>

    <div v-else-if="drives.length === 0" class="pp-card text-center py-5">
      <i class="bi bi-briefcase" style="font-size:2rem; color:var(--brand-muted);"></i>
      <p class="mt-2" style="color:var(--brand-muted);">No open drives found at the moment.</p>
    </div>

    <div v-else class="row g-3">
      <div class="col-md-6 col-lg-4" v-for="d in drives" :key="d.id">
        <div class="drive-card">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <h6 style="margin:0; font-weight:700;">{{ d.job_title }}</h6>
            <StatusBadge :status="d.already_applied ? 'applied' : (d.is_eligible ? 'approved' : 'rejected')" />
          </div>

          <div style="font-size:0.82rem; color:var(--brand-muted); margin-bottom:0.5rem;">
            <i class="bi bi-building me-1"></i>{{ d.company_name || 'Company' }}
            <span class="ms-2"><i class="bi bi-geo-alt me-1"></i>{{ d.job_location || 'TBD' }}</span>
          </div>

          <div v-if="d.salary_package" style="font-size:0.82rem; color:var(--brand-muted); margin-bottom:0.5rem;">
            <i class="bi bi-cash me-1"></i>{{ d.salary_package }}
          </div>

          <div v-if="d.job_description" style="font-size:0.82rem; color:var(--brand-muted); margin-bottom:0.75rem; max-height:3.2em; overflow:hidden;">
            {{ d.job_description }}
          </div>

          <div class="d-flex gap-2 align-items-center mb-2" style="font-size:0.8rem; color:var(--brand-muted);">
            <span v-if="d.min_cgpa"><i class="bi bi-graph-up me-1"></i>Min CGPA: {{ d.min_cgpa }}</span>
            <span v-if="d.application_deadline"><i class="bi bi-calendar me-1"></i>{{ formatDate(d.application_deadline) }}</span>
          </div>

          <!-- Eligibility issues -->
          <div v-if="!d.is_eligible && d.eligibility_issues?.length" class="pp-alert pp-alert-warning mb-2" style="font-size:0.8rem; padding:0.5rem 0.75rem;">
            <div v-for="(issue, i) in d.eligibility_issues" :key="i">{{ issue }}</div>
          </div>

          <!-- Actions -->
          <div class="mt-2">
            <span v-if="d.already_applied" class="status-badge badge-applied">
              <i class="bi bi-check-circle me-1"></i>Applied{{ d.application_status ? ' — ' + d.application_status : '' }}
            </span>
            <button
              v-else-if="d.is_eligible"
              class="btn btn-sm btn-primary"
              :disabled="applying === d.id"
              @click="apply(d.id)"
            >
              <span v-if="applying === d.id" class="spinner-border spinner-border-sm me-1"></span>
              <i v-else class="bi bi-send me-1"></i>Apply Now
            </button>
            <span v-else class="status-badge badge-rejected" style="font-size:0.75rem;">Not Eligible</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Apply result message -->
    <div v-if="applyMsg" class="pp-alert pp-alert-success mt-3">{{ applyMsg }}</div>
    <div v-if="applyErr" class="pp-alert pp-alert-danger mt-3">{{ applyErr }}</div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const drives   = ref([])
const loading  = ref(true)
const search   = ref('')
const applying = ref(null)
const applyMsg = ref('')
const applyErr = ref('')

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' }) : '—'
}

async function fetchDrives() {
  loading.value = true
  const params = {}
  if (search.value) params.q = search.value
  const { data } = await api.get('/student/drives', { params })
  drives.value  = data
  loading.value = false
}

async function apply(driveId) {
  applying.value = driveId
  applyMsg.value = ''
  applyErr.value = ''
  try {
    await api.post(`/student/apply/${driveId}`, {})
    applyMsg.value = 'Application submitted successfully!'
    // refresh list to update applied status
    await fetchDrives()
  } catch (e) {
    applyErr.value = e.response?.data?.message || 'Application failed.'
  } finally {
    applying.value = null
  }
}

onMounted(fetchDrives)
</script>