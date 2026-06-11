import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getUserInfo, updateUserInfo as apiUpdateUser } from '@/api/endpoints'

export const useUserStore = defineStore('user', () => {
  const token = ref('')
  const ouid = ref('')
  const phone = ref('')
  const nickname = ref('球友')
  const avatar = ref('')
  const gender = ref(0)
  const birthday = ref('')
  const balance = ref(0) // 分
  const totalPlays = ref(0)
  const totalDuration = ref(0)
  const totalDays = ref(0)
  const lastShopId = ref<number | null>(null)

  const isLoggedIn = computed(() => !!token.value)
  const balanceYuan = computed(() => (balance.value / 100).toFixed(2))

  async function fetchUserInfo() {
    const res = await getUserInfo()
    if (res.code === 200 && res.data) {
      const d = res.data
      ouid.value = d.ouid
      phone.value = d.phone || ''
      nickname.value = d.nickname
      avatar.value = d.avatar
      gender.value = d.gender
      birthday.value = d.birthday
      balance.value = d.balance
      totalPlays.value = d.total_plays
      totalDuration.value = d.total_duration
      totalDays.value = d.total_days
      lastShopId.value = d.last_shop_id
    }
  }

  async function updateProfile(data: Record<string, any>) {
    const res = await apiUpdateUser(data)
    if (res.code === 200 && res.data) {
      const d = res.data
      nickname.value = d.nickname
      avatar.value = d.avatar
      gender.value = d.gender
      birthday.value = d.birthday
    }
  }

  function setLoginData(t: string, user: any) {
    token.value = t
    ouid.value = user.ouid
    phone.value = user.phone || ''
    nickname.value = user.nickname
    avatar.value = user.avatar
    balance.value = user.balance
    totalPlays.value = user.total_plays
    totalDuration.value = user.total_duration
    totalDays.value = user.total_days
    lastShopId.value = user.last_shop_id
  }

  function setBalance(val: number) {
    balance.value = val
  }

  function logout() {
    token.value = ''
    ouid.value = ''
    phone.value = ''
    nickname.value = '球友'
    avatar.value = ''
    gender.value = 0
    birthday.value = ''
    balance.value = 0
    totalPlays.value = 0
    totalDuration.value = 0
    totalDays.value = 0
    lastShopId.value = null
  }

  return {
    token, ouid, phone, nickname, avatar, gender, birthday,
    balance, balanceYuan, totalPlays, totalDuration, totalDays,
    lastShopId, isLoggedIn,
    fetchUserInfo, updateProfile, setLoginData, setBalance, logout,
  }
}, {
  persist: {
    key: 'dn-user',
    pick: ['token', 'ouid', 'lastShopId'],
  },
})
