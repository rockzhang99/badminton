import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getSiteReserve } from '@/api/endpoints'

export interface SelectedSlot {
  site_id: number
  site_name: string
  slot_id: number
  slot_name: string
  date: string
  price: number
}

export const useBookingStore = defineStore('booking', () => {
  const selectedDate = ref('')
  const matrix = ref<any>(null) // 场地×时段矩阵
  const selectedSlots = ref<SelectedSlot[]>([])
  const loading = ref(false)

  const totalAmount = computed(() =>
    selectedSlots.value.reduce((sum, s) => sum + s.price, 0)
  )

  const totalAmountYuan = computed(() =>
    (totalAmount.value / 100).toFixed(2)
  )

  const slotCount = computed(() => selectedSlots.value.length)

  async function fetchMatrix(shopId: number, date: string) {
    selectedDate.value = date
    loading.value = true
    try {
      const res = await getSiteReserve(shopId, date)
      if (res.code === 200) {
        matrix.value = res.data
      }
    } finally {
      loading.value = false
    }
    // 切换日期时清空已选
    selectedSlots.value = []
  }

  function toggleSlot(
    siteId: number,
    siteName: string,
    slotId: number,
    slotName: string,
    date: string,
    price: number,
  ) {
    const idx = selectedSlots.value.findIndex(
      s => s.site_id === siteId && s.slot_id === slotId
    )
    if (idx >= 0) {
      selectedSlots.value.splice(idx, 1)
    } else {
      selectedSlots.value.push({
        site_id: siteId,
        site_name: siteName,
        slot_id: slotId,
        slot_name: slotName,
        date,
        price,
      })
    }
  }

  function isSelected(siteId: number, slotId: number): boolean {
    return selectedSlots.value.some(
      s => s.site_id === siteId && s.slot_id === slotId
    )
  }

  function clearSelection() {
    selectedSlots.value = []
  }

  function reset() {
    selectedDate.value = ''
    matrix.value = null
    selectedSlots.value = []
  }

  return {
    selectedDate, matrix, selectedSlots, loading,
    totalAmount, totalAmountYuan, slotCount,
    fetchMatrix, toggleSlot, isSelected, clearSelection, reset,
  }
})
