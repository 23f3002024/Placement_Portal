<template>
  <div class="auth-wrapper">
    <div class="auth-card text-center">
      <div style="font-size:3rem; margin-bottom:1rem;">🚫</div>
      <h2 style="font-size:1.5rem; margin-bottom:0.75rem;">Account Blocked</h2>
      <div class="pp-alert pp-alert-danger mb-4" style="text-align:left;">
        <i class="bi bi-exclamation-triangle me-2"></i>
        {{ reason }}
      </div>
      <p style="color:var(--brand-muted); font-size:0.9rem; margin-bottom:1.5rem;">
        If you believe this is an error, contact the institute administration.
      </p>
      <router-link to="/login" class="btn btn-outline-primary" @click="clear">
        <i class="bi bi-arrow-left me-1"></i>Back to Login
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const reason = ref('Your account has been blocked.')

onMounted(() => {
  const stored = localStorage.getItem('pp_blocked_reason')
  if (stored) reason.value = stored
})

function clear() {
  localStorage.removeItem('pp_blocked_reason')
}
</script>
