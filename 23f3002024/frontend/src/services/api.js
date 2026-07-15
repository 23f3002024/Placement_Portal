import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

// attach JWT token to every request if present
api.interceptors.request.use(config => {
  const token = localStorage.getItem('pp_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// handle 401 globally - token expired or invalid
// handle 403 - blacklisted or deactivated
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('pp_token')
      localStorage.removeItem('pp_user')
      window.location.href = '/login'
    }
    if (error.response?.status === 403) {
      const msg = error.response?.data?.message || ''
      if (msg.toLowerCase().includes('blacklisted') || msg.toLowerCase().includes('deactivated')) {
        localStorage.setItem('pp_blocked_reason', msg)
        localStorage.removeItem('pp_token')
        localStorage.removeItem('pp_user')
        window.location.href = '/blocked'
      }
    }
    return Promise.reject(error)
  }
)

export default api