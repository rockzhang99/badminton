import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getTimeEnum } from '@/api/endpoints'

export interface TimeSlotItem {
  id: number
  name: string
  start_time: string
  end_time: string
}

export const useEnumStore = defineStore('enum', () => {
  const timeSlots = ref<TimeSlotItem[]>([])

  async function fetchTimeSlots() {
    const res = await getTimeEnum()
    if (res.code === 200 && res.data?.time_enum) {
      timeSlots.value = res.data.time_enum
    }
  }

  return { timeSlots, fetchTimeSlots }
})
