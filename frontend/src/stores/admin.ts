import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAdminStore = defineStore('admin', () => {
  const token = ref('')
  const username = ref('')

  const isLoggedIn = computed(() => !!token.value)

  function setLoginData(t: string, user: string) {
    token.value = t
    username.value = user
  }

  function logout() {
    token.value = ''
    username.value = ''
  }

  return { token, username, isLoggedIn, setLoginData, logout }
}, {
  persist: {
    key: 'dn-admin',
    pick: ['token', 'username'],
  },
})
