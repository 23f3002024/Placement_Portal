<template>
  <AppLayout>
    <div class="page-header">
      <h2>All Applications</h2>
      <p>Full view of every student application across all drives</p>
    </div>

    <div class="pp-card">
      <div v-if="loading" class="text-center py-4"><div class="pp-spinner mx-auto"></div></div>
      <table v-else class="pp-table">
        <thead>
          <tr><th>Student</th><th>Company</th><th>Job Title</th><th>Applied</th><th>Status</th></tr>
        </thead>
        <tbody>
          <tr v-for="a in applications" :key="a.id">
            <td>
              <div style="font-weight:600;">{{ a.student_name }}</div>
              <div style="font-size:0.78rem; color:var(--brand-muted);">{{ a.student_email }}</div>
            </td>
            <td>{{ a.company_name }}</td>
            <td>{{ a.job_title }}</td>
            <td style="font-size:0.85rem;">{{ formatDate(a.applied_at) }}</td>
            <td><StatusBadge :status="a.status" /></td>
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

const applications = ref([])
const loading      = ref(false)

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('en-IN') : '—'
}

async function fetchApplications() {
  loading.value = true
  const { data } = await api.get('/admin/applications')
  applications.value = data
  loading.value      = false
}

onMounted(fetchApplications)
</script>