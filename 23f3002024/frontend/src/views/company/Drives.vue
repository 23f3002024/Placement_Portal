<template>
  <AppLayout>
    <div class="page-header d-flex align-items-center justify-content-between">
      <div>
        <h2>Placement Drives</h2>
        <p>Create and manage your recruitment drives</p>
      </div>
      <button class="btn btn-primary" @click="showModal = true">
        <i class="bi bi-plus-lg me-1"></i>New Drive
      </button>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="pp-spinner mx-auto"></div></div>

    <div v-else-if="drives.length === 0" class="pp-card text-center py-5">
      <i class="bi bi-briefcase" style="font-size:2rem; color:var(--brand-muted);"></i>
      <p class="mt-2" style="color:var(--brand-muted);">No drives yet. Create your first placement drive.</p>
    </div>

    <div v-else class="row g-3">
      <div class="col-md-6 col-lg-4" v-for="d in drives" :key="d.id">
        <div class="drive-card">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <h6 style="margin:0; font-weight:700;">{{ d.job_title }}</h6>
            <StatusBadge :status="d.status" />
          </div>
          <div style="font-size:0.82rem; color:var(--brand-muted); margin-bottom:0.75rem;">
            <i class="bi bi-geo-alt me-1"></i>{{ d.job_location || 'Location TBD' }}
            <span class="ms-2"><i class="bi bi-cash me-1"></i>{{ d.salary_package || 'Not disclosed' }}</span>
          </div>
          <div class="d-flex gap-2 align-items-center" style="font-size:0.8rem; color:var(--brand-muted);">
            <span><i class="bi bi-people me-1"></i>{{ d.applicant_count }} applicants</span>
            <span><i class="bi bi-calendar me-1"></i>{{ formatDate(d.application_deadline) }}</span>
          </div>
          <div class="d-flex gap-2 mt-2">
            <button class="btn btn-sm btn-outline-primary" @click="viewApplications(d.id)">View Applicants</button>
            <button v-if="d.status !== 'closed'" class="btn btn-sm btn-outline-secondary" @click="closeDrive(d.id)">Close</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create Drive Modal -->
    <div v-if="showModal" class="modal-backdrop-custom" @click.self="showModal=false">
      <div class="pp-card" style="max-width:560px; width:100%; max-height:90vh; overflow-y:auto;">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 style="margin:0;">Create Placement Drive</h5>
          <button class="btn-close btn-close-white" @click="showModal=false"></button>
        </div>

        <div v-if="formError" class="pp-alert pp-alert-danger mb-3">{{ formError }}</div>

        <form @submit.prevent="createDrive">
          <div class="row g-3">
            <div class="col-12">
              <label class="form-label">Job Title *</label>
              <input v-model="newDrive.job_title" class="form-control" placeholder="e.g. Software Engineer" required />
            </div>
            <div class="col-6">
              <label class="form-label">Location</label>
              <input v-model="newDrive.job_location" class="form-control" placeholder="Bangalore / Remote" />
            </div>
            <div class="col-6">
              <label class="form-label">Salary Package</label>
              <input v-model="newDrive.salary_package" class="form-control" placeholder="8-12 LPA" />
            </div>
            <div class="col-12">
              <label class="form-label">Job Description</label>
              <textarea v-model="newDrive.job_description" class="form-control" rows="3" placeholder="Describe the role..."></textarea>
            </div>
            <div class="col-4">
              <label class="form-label">Min CGPA</label>
              <input v-model="newDrive.min_cgpa" type="number" step="0.1" min="0" max="10" class="form-control" placeholder="6.0" />
            </div>
            <div class="col-8">
              <label class="form-label">Eligible Branches (comma-separated)</label>
              <input v-model="newDrive.eligible_branches" class="form-control" placeholder="CSE,IT,ECE" />
            </div>
            <div class="col-6">
              <label class="form-label">Eligible Years (comma-separated)</label>
              <input v-model="newDrive.eligible_years" class="form-control" placeholder="3,4" />
            </div>
            <div class="col-6">
              <label class="form-label">Application Deadline</label>
              <input v-model="newDrive.application_deadline" type="datetime-local" class="form-control" />
            </div>
          </div>
          <div class="d-flex gap-2 mt-4">
            <button type="submit" class="btn btn-primary" :disabled="creating">
              <span v-if="creating" class="spinner-border spinner-border-sm me-1"></span>Create Drive
            </button>
            <button type="button" class="btn btn-outline-secondary" @click="showModal=false">Cancel</button>
          </div>
        </form>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import api from '@/services/api'

const router    = useRouter()
const drives    = ref([])
const loading   = ref(true)
const showModal = ref(false)
const creating  = ref(false)
const formError = ref('')
const newDrive  = ref({ job_title:'', job_location:'', salary_package:'', job_description:'', min_cgpa:'', eligible_branches:'', eligible_years:'', application_deadline:'' })

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' }) : '—'
}

async function fetchDrives() {
  loading.value = true
  const { data } = await api.get('/company/drives')
  drives.value  = data
  loading.value = false
}

async function createDrive() {
  creating.value = true
  formError.value = ''
  try {
    await api.post('/company/drives', newDrive.value)
    showModal.value = false
    newDrive.value  = { job_title:'', job_location:'', salary_package:'', job_description:'', min_cgpa:'', eligible_branches:'', eligible_years:'', application_deadline:'' }
    fetchDrives()
  } catch (e) {
    formError.value = e.response?.data?.message || 'Failed to create drive.'
  } finally {
    creating.value = false
  }
}

async function closeDrive(id) {
  if (!confirm('Close this drive? Students will no longer be able to apply.')) return
  await api.put(`/company/drives/${id}/close`)
  fetchDrives()
}

function viewApplications(driveId) {
  router.push({ path: '/company/applications', query: { drive: driveId } })
}

onMounted(fetchDrives)
</script>

<style scoped>
.modal-backdrop-custom {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.7);
  display: flex; align-items: center; justify-content: center;
  z-index: 999;
  padding: 1rem;
}
</style>