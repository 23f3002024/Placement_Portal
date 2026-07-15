<template>
  <AppLayout>
    <div class="page-header d-flex align-items-center justify-content-between">
      <div>
        <h2>Companies</h2>
        <p>Manage company registrations and approvals</p>
      </div>
    </div>

    <!-- Filters -->
    <div class="pp-card mb-3">
      <div class="row g-2 align-items-end">
        <div class="col-md-5">
          <label class="form-label">Search</label>
          <input v-model="search" class="form-control" placeholder="Company name..." @input="fetchCompanies" />
        </div>
        <div class="col-md-3">
          <label class="form-label">Status</label>
          <select v-model="statusFilter" class="form-select" @change="fetchCompanies">
            <option value="">All</option>
            <option>pending</option><option>approved</option><option>rejected</option>
          </select>
        </div>
      </div>
    </div>

    <div class="pp-card">
      <div v-if="loading" class="text-center py-4"><div class="pp-spinner mx-auto"></div></div>
      <div v-else-if="companies.length === 0" style="color:var(--brand-muted); padding:1rem 0;">No companies found.</div>
      <table v-else class="pp-table">
        <thead>
          <tr>
            <th>Company</th><th>Industry</th><th>HR Email</th><th>Status</th><th>Blacklisted</th><th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in companies" :key="c.id">
            <td>
              <div style="font-weight:600;">{{ c.company_name }}</div>
              <div style="font-size:0.78rem; color:var(--brand-muted);">{{ c.website }}</div>
            </td>
            <td>{{ c.industry || '—' }}</td>
            <td style="font-size:0.85rem;">{{ c.hr_email }}</td>
            <td><StatusBadge :status="c.approval_status" /></td>
            <td>
              <span v-if="c.is_blacklisted" class="status-badge badge-rejected">Yes</span>
              <span v-else style="color:var(--brand-muted); font-size:0.85rem;">No</span>
            </td>
            <td>
              <div class="d-flex gap-1 flex-wrap">
                <button v-if="c.approval_status==='pending'" class="btn btn-sm btn-success" @click="action(c.id,'approve')">Approve</button>
                <button v-if="c.approval_status==='pending'" class="btn btn-sm btn-danger"  @click="action(c.id,'reject')">Reject</button>
                <button class="btn btn-sm" :class="c.is_blacklisted ? 'btn-warning' : 'btn-outline-danger'" @click="action(c.id,'blacklist')">
                  {{ c.is_blacklisted ? 'Unblacklist' : 'Blacklist' }}
                </button>
              </div>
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

const companies    = ref([])
const loading      = ref(false)
const search       = ref('')
const statusFilter = ref('')

async function fetchCompanies() {
  loading.value = true
  const params = {}
  if (search.value)       params.q      = search.value
  if (statusFilter.value) params.status = statusFilter.value
  const { data } = await api.get('/admin/companies', { params })
  companies.value = data
  loading.value = false
}

async function action(id, type) {
  await api.put(`/admin/companies/${id}/${type}`)
  fetchCompanies()
}

onMounted(fetchCompanies)
</script>