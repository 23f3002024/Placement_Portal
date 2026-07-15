<template>
  <AppLayout>
    <div class="page-header">
      <h2>Company Profile</h2>
      <p>Update your company details and contact info</p>
    </div>

    <div class="pp-card" style="max-width:600px;">
      <div v-if="success" class="pp-alert pp-alert-success mb-3">{{ success }}</div>
      <div v-if="error"   class="pp-alert pp-alert-danger  mb-3">{{ error }}</div>

      <form @submit.prevent="save">
        <div class="row g-3">
          <div class="col-12">
            <label class="form-label">Company Name</label>
            <input v-model="form.company_name" class="form-control" disabled style="opacity:0.6;" />
            <div style="font-size:0.75rem; color:var(--brand-muted); margin-top:4px;">Contact admin to change company name.</div>
          </div>
          <div class="col-6">
            <label class="form-label">HR Contact Name</label>
            <input v-model="form.hr_contact" class="form-control" />
          </div>
          <div class="col-6">
            <label class="form-label">HR Email</label>
            <input v-model="form.hr_email" type="email" class="form-control" />
          </div>
          <div class="col-6">
            <label class="form-label">Phone</label>
            <input v-model="form.phone" class="form-control" placeholder="+91..." />
          </div>
          <div class="col-6">
            <label class="form-label">Industry</label>
            <select v-model="form.industry" class="form-select">
              <option>IT / Software</option><option>Finance</option><option>Manufacturing</option>
              <option>Consulting</option><option>Healthcare</option><option>Other</option>
            </select>
          </div>
          <div class="col-12">
            <label class="form-label">Website</label>
            <input v-model="form.website" class="form-control" placeholder="https://" />
          </div>
          <div class="col-12">
            <label class="form-label">About the Company</label>
            <textarea v-model="form.description" class="form-control" rows="4" placeholder="Brief description..."></textarea>
          </div>
        </div>
        <button type="submit" class="btn btn-primary mt-4" :disabled="saving">
          <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>Save Changes
        </button>
      </form>
    </div>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import api from '@/services/api'

const form    = ref({})
const saving  = ref(false)
const success = ref('')
const error   = ref('')

onMounted(async () => {
  const { data } = await api.get('/company/profile')
  form.value = { ...data }
})

async function save() {
  saving.value  = true
  success.value = ''
  error.value   = ''
  try {
    await api.put('/company/profile', form.value)
    success.value = 'Profile updated successfully.'
  } catch (e) {
    error.value = e.response?.data?.message || 'Update failed.'
  } finally {
    saving.value = false
  }
}
</script>