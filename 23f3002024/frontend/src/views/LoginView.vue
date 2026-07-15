<template>
  <div class="auth-wrapper">
    <div class="auth-card">
      <div class="auth-logo">Placement<span>Portal</span></div>

      <div v-if="error" class="pp-alert pp-alert-danger mb-3">{{ error }}</div>

      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label class="form-label">Email Address</label>
          <input v-model="form.email" type="email" class="form-control" placeholder="you@institute.edu" required />
        </div>

        <div class="mb-4">
          <label class="form-label">Password</label>
          <input v-model="form.password" type="password" class="form-control" placeholder="••••••••" required />
        </div>

        <button type="submit" class="btn btn-primary w-100" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Sign In
        </button>
      </form>

      <p class="text-center mt-3 mb-0" style="color: var(--brand-muted); font-size:0.9rem;">
        New company or student?
        <router-link to="/register">Create account</router-link>
      </p>

      <div class="mt-4 pt-3" style="border-top: 1px solid var(--brand-border)">
        <p style="font-size:0.78rem; color: var(--brand-muted); margin:0 0 0.5rem; text-align:center;">Quick Demo Login</p>
        <div class="d-flex gap-2">
          <button class="btn btn-sm btn-outline-primary flex-fill" @click="demoLogin('admin@institute.com','admin123')">Admin</button>
          <button class="btn btn-sm btn-outline-primary flex-fill" @click="demoLogin('company@demo.com','demo123')">Company</button>
          <button class="btn btn-sm btn-outline-primary flex-fill" @click="demoLogin('student@demo.com','demo123')">Student</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const auth   = useAuthStore()

const form    = ref({ email: '', password: '' })
const loading = ref(false)
const error   = ref('')

async function handleLogin() {
  loading.value = true
  error.value   = ''
  try {
    const role = await auth.login(form.value.email, form.value.password)
    router.push(`/${role}`)
  } catch (e) {
    const msg = e.response?.data?.message || 'Login failed. Check your credentials.'
    if (e.response?.status === 403 && (msg.toLowerCase().includes('blacklisted') || msg.toLowerCase().includes('deactivated'))) {
      localStorage.setItem('pp_blocked_reason', msg)
      router.push('/blocked')
    } else {
      error.value = msg
    }
  } finally {
    loading.value = false
  }
}

function demoLogin(email, password) {
  form.value = { email, password }
  handleLogin()
}
</script>