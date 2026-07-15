import { defineStore } from 'pinia'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('pp_token') || null,
    user: JSON.parse(localStorage.getItem('pp_user') || 'null'),
    profile: JSON.parse(localStorage.getItem('pp_profile') || 'null'),
    profileId: localStorage.getItem('pp_profile_id') || null,
  }),

  getters: {
    isLoggedIn: s => !!s.token,
    isAdmin:    s => s.user?.role === 'admin',
    isCompany:  s => s.user?.role === 'company',
    isStudent:  s => s.user?.role === 'student',
    role:       s => s.user?.role || null,
  },

  actions: {
    async login(email, password) {
      const { data } = await api.post('/auth/login', { email, password })
      this.token = data.token
      this.user = data.user
      this.profileId = data.profile_id

      localStorage.setItem('pp_token', data.token)
      localStorage.setItem('pp_user', JSON.stringify(data.user))
      localStorage.setItem('pp_profile_id', data.profile_id)

      // fetch full profile after login
      await this.fetchProfile()
      return data.user.role
    },

    async fetchProfile() {
      try {
        const { data } = await api.get('/auth/me')
        this.user = data
        this.profile = data.profile || null
        localStorage.setItem('pp_user', JSON.stringify(data))
        localStorage.setItem('pp_profile', JSON.stringify(data.profile || null))
      } catch (e) {
        // silently ignore
      }
    },

    logout() {
      this.token = null
      this.user = null
      this.profile = null
      this.profileId = null
      localStorage.removeItem('pp_token')
      localStorage.removeItem('pp_user')
      localStorage.removeItem('pp_profile')
      localStorage.removeItem('pp_profile_id')
    }
  }
})