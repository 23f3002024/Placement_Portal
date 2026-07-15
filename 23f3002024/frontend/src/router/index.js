import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

// Auth
import LoginView      from '@/views/LoginView.vue'
import RegisterView   from '@/views/RegisterView.vue'
import BlockedView    from '@/views/BlockedView.vue'

// Admin
import AdminDashboard    from '@/views/admin/Dashboard.vue'
import AdminCompanies    from '@/views/admin/Companies.vue'
import AdminStudents     from '@/views/admin/Students.vue'
import AdminDrives       from '@/views/admin/Drives.vue'
import AdminApplications from '@/views/admin/Applications.vue'
import AdminReports      from '@/views/admin/Reports.vue'

// Company
import CompanyDashboard    from '@/views/company/Dashboard.vue'
import CompanyProfile      from '@/views/company/Profile.vue'
import CompanyDrives       from '@/views/company/Drives.vue'
import CompanyApplications from '@/views/company/Applications.vue'

// Student
import StudentDashboard    from '@/views/students/Dashboard.vue'
import StudentProfile      from '@/views/students/Profile.vue'
import StudentDrives       from '@/views/students/Drives.vue'
import StudentApplications from '@/views/students/Applications.vue'

const routes = [
  { path: '/',         redirect: '/login' },
  { path: '/login',    component: LoginView,    meta: { guest: true } },
  { path: '/register', component: RegisterView, meta: { guest: true } },
  { path: '/blocked',  component: BlockedView },

  // Admin
  { path: '/admin',              component: AdminDashboard,    meta: { role: 'admin' } },
  { path: '/admin/companies',    component: AdminCompanies,    meta: { role: 'admin' } },
  { path: '/admin/students',     component: AdminStudents,     meta: { role: 'admin' } },
  { path: '/admin/drives',       component: AdminDrives,       meta: { role: 'admin' } },
  { path: '/admin/applications', component: AdminApplications, meta: { role: 'admin' } },
  { path: '/admin/reports',      component: AdminReports,      meta: { role: 'admin' } },

  // Company
  { path: '/company',              component: CompanyDashboard,    meta: { role: 'company' } },
  { path: '/company/profile',      component: CompanyProfile,      meta: { role: 'company' } },
  { path: '/company/drives',       component: CompanyDrives,       meta: { role: 'company' } },
  { path: '/company/applications', component: CompanyApplications, meta: { role: 'company' } },

  // Student
  { path: '/student',              component: StudentDashboard,    meta: { role: 'student' } },
  { path: '/student/profile',      component: StudentProfile,      meta: { role: 'student' } },
  { path: '/student/drives',       component: StudentDrives,       meta: { role: 'student' } },
  { path: '/student/applications', component: StudentApplications, meta: { role: 'student' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  // lazy-init store inside guard to avoid pinia timing issues
  const auth = useAuthStore()

  if (to.meta.guest && auth.isLoggedIn) {
    // already logged in, send to dashboard
    return next(`/${auth.role}`)
  }

  if (to.meta.role) {
    if (!auth.isLoggedIn) return next('/login')
    if (auth.role !== to.meta.role) return next(`/${auth.role}`)
  }

  next()
})

export default router