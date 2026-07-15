<template>
  <AppLayout>
    <div v-if="loading" class="text-center py-5"><div class="pp-spinner mx-auto"></div></div>

    <template v-else>
      <div class="page-header">
        <h2>Welcome back, {{ data.student?.name || 'Student' }} 👋</h2>
        <p>{{ data.student?.branch }} · Year {{ data.student?.year }} · CGPA {{ data.student?.cgpa }}</p>
      </div>

      <!-- Stats -->
      <div class="row g-3 mb-4">
        <div class="col-6 col-md-4">
          <div class="stat-card" style="--accent-color: var(--brand-accent)">
            <div class="stat-value">{{ data.available_drives || 0 }}</div>
            <div class="stat-label">Open Drives</div>
            <i class="bi bi-briefcase-fill stat-icon"></i>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="stat-card" style="--accent-color: var(--brand-warn)">
            <div class="stat-value">{{ data.total_applications || 0 }}</div>
            <div class="stat-label">Applications Sent</div>
            <i class="bi bi-send-fill stat-icon"></i>
          </div>
        </div>
        <div class="col-6 col-md-4">
          <div class="stat-card" style="--accent-color: var(--brand-accent2)">
            <div class="stat-value">{{ data.selected_count || 0 }}</div>
            <div class="stat-label">Selections</div>
            <i class="bi bi-trophy-fill stat-icon"></i>
          </div>
        </div>
      </div>

      <!-- Quick actions -->
      <div class="row g-3">
        <div class="col-md-6">
          <router-link to="/student/drives" class="pp-card d-block text-decoration-none" style="cursor:pointer;">
            <div class="d-flex align-items-center gap-3">
              <div style="width:44px;height:44px; background:rgba(79,142,247,0.12); border-radius:10px; display:flex; align-items:center; justify-content:center;">
                <i class="bi bi-search text-accent" style="font-size:1.2rem;"></i>
              </div>
              <div>
                <div style="font-weight:700; font-family: var(--font-display);">Browse Drives</div>
                <div style="font-size:0.82rem; color:var(--brand-muted);">Explore and apply to open placement drives</div>
              </div>
            </div>
          </router-link>
        </div>
        <div class="col-md-6">
          <router-link to="/student/applications" class="pp-card d-block text-decoration-none" style="cursor:pointer;">
            <div class="d-flex align-items-center gap-3">
              <div style="width:44px;height:44px; background:rgba(56,217,169,0.12); border-radius:10px; display:flex; align-items:center; justify-content:center;">
                <i class="bi bi-file-earmark-check text-accent2" style="font-size:1.2rem;"></i>
              </div>
              <div>
                <div style="font-weight:700; font-family: var(--font-display);">My Applications</div>
                <div style="font-size:0.82rem; color:var(--brand-muted);">Track all your applications and statuses</div>
              </div>
            </div>
          </router-link>
        </div>
      </div>

      <!-- Resume alert -->
      <div v-if="!data.student?.resume_filename" class="pp-alert pp-alert-info mt-4">
        <i class="bi bi-exclamation-circle me-2"></i>
        Your resume is not uploaded. <router-link to="/student/profile">Upload it now</router-link> so companies can review it.
      </div>
    </template>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AppLayout from '@/components/AppLayout.vue'
import api from '@/services/api'

const loading = ref(true)
const data    = ref({})

onMounted(async () => {
  const { data: d } = await api.get('/student/dashboard')
  data.value    = d
  loading.value = false
})
</script>