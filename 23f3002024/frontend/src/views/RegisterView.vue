<template>
  <div class="auth-wrapper">
    <div class="auth-card" style="max-width:520px">
      <div class="auth-logo">Placement<span>Portal</span></div>

      <!-- Role Toggle -->
      <div class="d-flex mb-4 p-1" style="background:var(--brand-mid); border-radius: var(--radius-sm); gap:4px;">
        <button
          class="btn flex-fill"
          :class="role === 'student' ? 'btn-primary' : ''"
          style="font-size:0.85rem; padding:0.4rem;"
          @click="role='student'"
        >Student</button>
        <button
          class="btn flex-fill"
          :class="role === 'company' ? 'btn-primary' : ''"
          style="font-size:0.85rem; padding:0.4rem;"
          @click="role='company'"
        >Company</button>
      </div>

      <div v-if="success" class="pp-alert pp-alert-success mb-3">{{ success }}</div>
      <div v-if="error"   class="pp-alert pp-alert-danger  mb-3">{{ error }}</div>

      <!-- Student Form -->
      <form v-if="role==='student'" @submit.prevent="register">
        <div class="row g-3">
          <div class="col-6">
            <label class="form-label">Full Name</label>
            <input v-model="s.name" class="form-control" placeholder="Raj Kumar" required />
          </div>
          <div class="col-6">
            <label class="form-label">Roll Number</label>
            <input v-model="s.roll_number" class="form-control" placeholder="2021CS001" />
          </div>
          <div class="col-12">
            <label class="form-label">Email</label>
            <input v-model="s.email" type="email" class="form-control" placeholder="raj@college.edu" required />
          </div>
          <div class="col-6">
            <label class="form-label">Branch</label>
            <select v-model="s.branch" class="form-select">
              <option value="">Select Branch</option>
              <option>CSE</option><option>IT</option><option>ECE</option>
              <option>EEE</option><option>ME</option><option>CE</option>
            </select>
          </div>
          <div class="col-3">
            <label class="form-label">Year</label>
            <select v-model="s.year" class="form-select">
              <option value="">Year</option>
              <option>1</option><option>2</option><option>3</option><option>4</option>
            </select>
          </div>
          <div class="col-3">
            <label class="form-label">CGPA</label>
            <input v-model="s.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" placeholder="8.5" />
          </div>
          <div class="col-12">
            <label class="form-label">Password</label>
            <input v-model="s.password" type="password" class="form-control" placeholder="Min 6 characters" required minlength="6" />
          </div>
        </div>
        <button type="submit" class="btn btn-primary w-100 mt-4" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Register as Student
        </button>
      </form>

      <!-- Company Form -->
      <form v-else @submit.prevent="register">
        <div class="row g-3">
          <div class="col-12">
            <label class="form-label">Company Name</label>
            <input v-model="c.company_name" class="form-control" placeholder="Acme Corp" required />
          </div>
          <div class="col-6">
            <label class="form-label">HR Name</label>
            <input v-model="c.name" class="form-control" placeholder="Priya Singh" required />
          </div>
          <div class="col-6">
            <label class="form-label">HR Contact</label>
            <input v-model="c.hr_contact" class="form-control" placeholder="HR contact name" />
          </div>
          <div class="col-12">
            <label class="form-label">Email</label>
            <input v-model="c.email" type="email" class="form-control" placeholder="hr@acmecorp.com" required />
          </div>
          <div class="col-6">
            <label class="form-label">Industry</label>
            <select v-model="c.industry" class="form-select">
              <option value="">Select</option>
              <option>IT / Software</option><option>Finance</option><option>Manufacturing</option>
              <option>Consulting</option><option>Healthcare</option><option>Other</option>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label">Website</label>
            <input v-model="c.website" class="form-control" placeholder="https://company.com" />
          </div>
          <div class="col-12">
            <label class="form-label">Password</label>
            <input v-model="c.password" type="password" class="form-control" placeholder="Min 6 characters" required minlength="6" />
          </div>
        </div>
        <button type="submit" class="btn btn-primary w-100 mt-4" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Register Company
        </button>
        <p class="mt-2 mb-0" style="font-size:0.8rem; color:var(--brand-muted); text-align:center;">
          Company registration requires admin approval before you can log in.
        </p>
      </form>

      <p class="text-center mt-3 mb-0" style="color:var(--brand-muted); font-size:0.9rem;">
        Already registered? <router-link to="/login">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '@/services/api'

const role    = ref('student')
const loading = ref(false)
const error   = ref('')
const success = ref('')

const s = ref({ name:'', email:'', password:'', roll_number:'', branch:'', year:'', cgpa:'', phone:'' })
const c = ref({ name:'', email:'', password:'', company_name:'', hr_contact:'', industry:'', website:'', phone:'' })

async function register() {
  loading.value = true
  error.value   = ''
  success.value = ''
  try {
    if (role.value === 'student') {
      await api.post('/auth/register/student', s.value)
      success.value = 'Registered successfully! You can now log in.'
    } else {
      await api.post('/auth/register/company', c.value)
      success.value = 'Company registered! Awaiting admin approval.'
    }
  } catch (e) {
    error.value = e.response?.data?.message || 'Registration failed.'
  } finally {
    loading.value = false
  }
}
</script>