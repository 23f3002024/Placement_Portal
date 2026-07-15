<template>
  <!-- Navbar -->
  <nav class="pp-navbar d-flex align-items-center justify-content-between">
    <div class="brand">Placement<span>Portal</span></div>
    <div class="d-flex align-items-center gap-3">
      <span style="font-size:0.8rem; color:var(--brand-muted);">
        <i :class="roleIcon"></i> {{ auth.user?.name }}
      </span>
      <button class="btn btn-sm btn-outline-danger" @click="logout" style="font-size:0.8rem; padding:0.3rem 0.8rem;">
        <i class="bi bi-box-arrow-right me-1"></i>Logout
      </button>
    </div>
  </nav>

  <div class="d-flex">
    <!-- Sidebar -->
    <aside class="pp-sidebar">
      <template v-for="section in navSections" :key="section.label">
        <div class="nav-section">{{ section.label }}</div>
        <router-link
          v-for="item in section.items"
          :key="item.to"
          :to="item.to"
          class="nav-link"
        >
          <i :class="item.icon"></i> {{ item.label }}
        </router-link>
      </template>
    </aside>

    <!-- Main content -->
    <main class="pp-main flex-grow-1">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const auth   = useAuthStore()
const router = useRouter()

const roleIcon = computed(() => ({
  admin:   'bi bi-shield-fill-check',
  company: 'bi bi-building',
  student: 'bi bi-mortarboard-fill',
}[auth.role] || 'bi bi-person'))

const adminNav = [
  { label: 'Main', items: [
    { to: '/admin',              label: 'Dashboard',    icon: 'bi bi-grid-1x2' },
    { to: '/admin/companies',    label: 'Companies',    icon: 'bi bi-building' },
    { to: '/admin/students',     label: 'Students',     icon: 'bi bi-people' },
    { to: '/admin/drives',       label: 'Drives',       icon: 'bi bi-briefcase' },
    { to: '/admin/applications', label: 'Applications', icon: 'bi bi-file-earmark-text' },
    { to: '/admin/reports',      label: 'Reports',      icon: 'bi bi-bar-chart-line' },
  ]}
]

const companyNav = [
  { label: 'Main', items: [
    { to: '/company',              label: 'Dashboard',    icon: 'bi bi-grid-1x2' },
    { to: '/company/profile',      label: 'Profile',      icon: 'bi bi-building' },
    { to: '/company/drives',       label: 'My Drives',    icon: 'bi bi-briefcase' },
    { to: '/company/applications', label: 'Applications', icon: 'bi bi-file-earmark-text' },
  ]}
]

const studentNav = [
  { label: 'Main', items: [
    { to: '/student',              label: 'Dashboard',    icon: 'bi bi-grid-1x2' },
    { to: '/student/profile',      label: 'My Profile',   icon: 'bi bi-person-circle' },
    { to: '/student/drives',       label: 'Browse Drives', icon: 'bi bi-briefcase' },
    { to: '/student/applications', label: 'My Applications', icon: 'bi bi-file-earmark-text' },
  ]}
]

const navSections = computed(() => {
  if (auth.isAdmin)   return adminNav
  if (auth.isCompany) return companyNav
  return studentNav
})

function logout() {
  auth.logout()
  router.push('/login')
}
</script>