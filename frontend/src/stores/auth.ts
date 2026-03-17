import { defineStore } from 'pinia'
import { ref } from 'vue'
import http from '../utils/http'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const username = ref(localStorage.getItem('username') || '')

  async function login(user: string, password: string) {
    const { data: res } = await http.post('/api/v1/auth/login', { username: user, password })
    token.value = res.data.token
    username.value = res.data.user.username
    localStorage.setItem('token', res.data.token)
    localStorage.setItem('username', res.data.user.username)
  }

  async function fetchMe() {
    try {
      const { data: res } = await http.get('/api/v1/auth/me')
      username.value = res.data.username
      localStorage.setItem('username', res.data.username)
    } catch {
      logout()
    }
  }

  function logout() {
    token.value = ''
    username.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('username')
  }

  const isLoggedIn = () => !!token.value

  return { token, username, login, logout, isLoggedIn, fetchMe }
})
