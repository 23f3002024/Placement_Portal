<template>
  <AppLayout>
    <div class="page-header">
      <h2>My Profile</h2>
      <p>Keep your academic info up to date for better eligibility matches</p>
    </div>

    <div class="row g-4">
      <!-- Profile form -->
      <div class="col-md-7">
        <div class="pp-card">
          <h5 style="font-size:1rem; margin-bottom:1.25rem;">Academic Details</h5>
          <div v-if="success" class="pp-alert pp-alert-success mb-3">{{ success }}</div>
          <div v-if="error"   class="pp-alert pp-alert-danger  mb-3">{{ error }}</div>

          <form @submit.prevent="save">
            <div class="row g-3">
              <div class="col-6">
                <label class="form-label">Full Name</label>
                <input v-model="form.name" class="form-control" required />
              </div>
              <div class="col-6">
                <label class="form-label">Roll Number</label>
                <input v-model="form.roll_number" class="form-control" />
              </div>
              <div class="col-6">
                <label class="form-label">Branch</label>
                <select v-model="form.branch" class="form-select">
                  <option value="">Select Branch</option>
                  <option>CSE</option><option>IT</option><option>ECE</option>
                  <option>EEE</option><option>ME</option><option>CE</option>
                </select>
              </div>
              <div class="col-3">
                <label class="form-label">Year</label>
                <select v-model="form.year" class="form-select">
                  <option value="">—</option>
                  <option>1</option><option>2</option><option>3</option><option>4</option>
                </select>
              </div>
              <div class="col-3">
                <label class="form-label">CGPA</label>
                <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" />
              </div>
              <div class="col-12">
                <label class="form-label">Phone</label>
                <input v-model="form.phone" class="form-control" placeholder="+91 ..." />
              </div>
              <div class="col-12">
                <label class="form-label">Skills (comma-separated)</label>
                <input v-model="form.skills" class="form-control" placeholder="Python, Django, React..." />
              </div>
              <div class="col-12">
                <label class="form-label">Bio</label>
                <textarea v-model="form.bio" class="form-control" rows="3" placeholder="A short intro about yourself..."></textarea>
              </div>
            </div>
            <button type="submit" class="btn btn-primary mt-4" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>Save Profile
            </button>
          </form>
        </div>
      </div>

      <!-- Resume -->
      <div class="col-md-5">
        <div class="pp-card">
          <h5 style="font-size:1rem; margin-bottom:1.25rem;">Resume</h5>
          <div v-if="form.resume_filename" class="pp-alert pp-alert-success mb-3">
            <i class="bi bi-file-earmark-check me-2"></i>
            Current: <strong>{{ form.resume_filename }}</strong>
          </div>
          <div v-else class="pp-alert pp-alert-warning mb-3">
            No resume uploaded yet.
          </div>

          <div v-if="uploadMsg" class="pp-alert pp-alert-success mb-3">{{ uploadMsg }}</div>
          <div v-if="uploadErr" class="pp-alert pp-alert-danger  mb-3">{{ uploadErr }}</div>

          <div class="mb-3">
            <label class="form-label">Upload Resume (PDF, DOC, DOCX)</label>
            <input type="file" accept=".pdf,.doc,.docx" class="form-control" @change="fileSelected" />
          </div>
          <button class="btn btn-primary" :disabled="!selectedFile || uploading" @click="uploadResume">
            <span v-if="uploading" class="spinner-border spinner-border-sm me-1"></span>Upload
          </button>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import api from '@/services/api'

const form         = ref({})
const saving       = ref(false)
const success      = ref('')
const error        = ref('')
const selectedFile = ref(null)
const uploading    = ref(false)
const uploadMsg    = ref('')
const uploadErr    = ref('')

onMounted(async () => {
  const { data } = await api.get('/student/profile')
  // also get user name from auth/me
  const me = await api.get('/auth/me')
  form.value = { ...data, name: me.data.name }
})

async function save() {
  saving.value  = true
  success.value = ''
  error.value   = ''
  try {
    await api.put('/student/profile', form.value)
    success.value = 'Profile saved.'
  } catch (e) {
    error.value = e.response?.data?.message || 'Save failed.'
  } finally {
    saving.value = false
  }
}

function fileSelected(e) {
  selectedFile.value = e.target.files[0] || null
}

async function uploadResume() {
  if (!selectedFile.value) return
  uploading.value = true
  uploadMsg.value = ''
  uploadErr.value = ''
  const fd = new FormData()
  fd.append('resume', selectedFile.value)
  try {
    const { data } = await api.post('/student/resume', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    uploadMsg.value        = 'Resume uploaded successfully.'
    form.value.resume_filename = data.filename
  } catch (e) {
    uploadErr.value = e.response?.data?.message || 'Upload failed.'
  } finally {
    uploading.value = false
  }
}
</script>