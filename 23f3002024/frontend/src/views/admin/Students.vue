<template>
  <AppLayout>
    <div class="page-header">
      <h2>Students</h2>
      <p>View, search and manage all registered students</p>
    </div>

    <div class="pp-card mb-3">
      <input v-model="search" class="form-control" placeholder="Search by name or email..." @input="fetchStudents" style="max-width:360px;" />
    </div>

    <div class="pp-card">
      <div v-if="loading" class="text-center py-4"><div class="pp-spinner mx-auto"></div></div>
      <div v-else-if="students.length === 0" style="color:var(--brand-muted); padding:1rem 0;">No students found.</div>
      <table v-else class="pp-table">
        <thead>
          <tr><th>Name</th><th>Branch / Year</th><th>CGPA</th><th>Blacklisted</th><th>Actions</th></tr>
        </thead>
        <tbody>
          <tr v-for="s in students" :key="s.id">
            <td>
              <div style="font-weight:600;">{{ s.name }}</div>
              <div style="font-size:0.78rem; color:var(--brand-muted);">{{ s.email }}</div>
            </td>
            <td>{{ s.branch || '—' }} / {{ s.year ? `Year ${s.year}` : '—' }}</td>
            <td>{{ s.cgpa || '—' }}</td>
            <td>
              <span v-if="s.is_blacklisted" class="status-badge badge-rejected">Yes</span>
              <span v-else style="color:var(--brand-muted); font-size:0.85rem;">No</span>
            </td>
            <td>
              <button class="btn btn-sm" :class="s.is_blacklisted ? 'btn-warning' : 'btn-outline-danger'" @click="blacklist(s.id)">
                {{ s.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
              </button>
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
import api from '@/services/api'

const students = ref([])
const loading  = ref(false)
const search   = ref('')

async function fetchStudents() {
  loading.value = true
  const params = search.value ? { q: search.value } : {}
  const { data } = await api.get('/admin/students', { params })
  students.value = data
  loading.value  = false
}

async function blacklist(id) {
  await api.put(`/admin/students/${id}/blacklist`)
  fetchStudents()
}



onMounted(fetchStudents)
</script>