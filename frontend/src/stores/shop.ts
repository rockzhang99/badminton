import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getShops, getShopDetail, getShopSurplusCount } from '@/api/endpoints'
import { useUserStore } from './user'

export interface ShopItem {
  id: number
  name: string
  address: string
  open_time: string
  close_time: string
  phone?: string
  description?: string
  facilities?: string
  tags?: string
  photos?: string
  longitude?: number
  latitude?: number
  sites?: { id: number; name: string }[]
}

export const useShopStore = defineStore('shop', () => {
  const shops = ref<ShopItem[]>([])
  const currentShop = ref<ShopItem | null>(null)
  const weekSurplus = ref<any[]>([])
  const loading = ref(false)

  const currentShopId = computed(() => currentShop.value?.id ?? 0)
  const isMultiShop = computed(() => shops.value.length > 1)

  async function fetchShops() {
    const res = await getShops()
    if (res.code === 200) {
      shops.value = res.data || []
      // 自动选中上次使用的门店
      if (shops.value.length > 0) {
        const userStore = useUserStore()
        const lastId = userStore.lastShopId
        const target = lastId
          ? shops.value.find(s => s.id === lastId)
          : shops.value[0]
        if (target) {
          await selectShop(target.id)
        }
      }
    }
  }

  async function selectShop(shopId: number) {
    if (currentShop.value?.id === shopId) return
    loading.value = true
    try {
      const res = await getShopDetail(shopId)
      if (res.code === 200) {
        currentShop.value = res.data
        // 更新用户最后使用的门店
        const userStore = useUserStore()
        userStore.lastShopId = shopId
      }
      // 同时拉一周剩余
      const surplusRes = await getShopSurplusCount(shopId)
      if (surplusRes.code === 200) {
        weekSurplus.value = surplusRes.data || []
      }
    } finally {
      loading.value = false
    }
  }

  async function refreshWeekSurplus() {
    if (!currentShopId.value) return
    const res = await getShopSurplusCount(currentShopId.value)
    if (res.code === 200) {
      weekSurplus.value = res.data || []
    }
  }

  return {
    shops, currentShop, weekSurplus, loading,
    currentShopId, isMultiShop,
    fetchShops, selectShop, refreshWeekSurplus,
  }
})
