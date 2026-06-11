<template>
  <view class="page-booking">
    <!-- 日期 Tab -->
    <view class="date-bar">
      <scroll-view scroll-x :show-scrollbar="false">
        <view class="date-tabs">
          <view
            v-for="d in dates"
            :key="d"
            class="date-tab"
            :class="{ active: d === selectedDate }"
            @click="onDateChange(d)"
          >
            <text class="date-weekday">{{ getWeekday(d) }}</text>
            <text class="date-num">{{ formatDay(d) }}</text>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- 矩阵 -->
    <view class="matrix-section">
      <BookingMatrix
        :matrix="bookingStore.matrix"
        :loading="bookingStore.loading"
        :date="selectedDate"
      />
    </view>

    <!-- 底部购物篮 -->
    <view class="cart-bar" v-if="bookingStore.slotCount > 0">
      <view class="cart-info">
        <text class="cart-count">已选 {{ bookingStore.slotCount }} 个时段</text>
        <text class="cart-amount">合计 <text class="price">¥{{ bookingStore.totalAmountYuan }}</text></text>
      </view>
      <view class="cart-btn" @click="goConfirm">
        <text>去结算</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from '@dcloudio/uni-app'
import { useBookingStore } from '@/stores/booking'
import { useShopStore } from '@/stores/shop'
import { getWeekDates, getWeekday, formatDate } from '@/utils'
import BookingMatrix from '@/components/BookingMatrix.vue'

const shopId = ref(0)
const selectedDate = ref('')
const dates = ref<string[]>([])

const bookingStore = useBookingStore()
const shopStore = useShopStore()

onMounted(() => {
  // 获取参数
  const pages = getCurrentPages()
  const page = pages[pages.length - 1]
  const options = (page as any).$page?.options || {}

  shopId.value = parseInt(options.shopId) || shopStore.currentShopId
  selectedDate.value = options.date || formatDate(new Date())
  dates.value = getWeekDates()

  loadMatrix()
})

function loadMatrix() {
  if (shopId.value) {
    bookingStore.fetchMatrix(shopId.value, selectedDate.value)
  }
}

function onDateChange(date: string) {
  selectedDate.value = date
  bookingStore.clearSelection()
  loadMatrix()
}

function goConfirm() {
  if (bookingStore.slotCount === 0) {
    uni.showToast({ title: '请选择时段', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: `/pages/confirm/confirm?shopId=${shopId.value}&date=${selectedDate.value}`
  })
}

function formatDay(dateStr: string): string {
  const parts = dateStr.split('-')
  return `${parseInt(parts[1])}/${parseInt(parts[2])}`
}
</script>

<style lang="scss" scoped>
.page-booking {
  min-height: 100vh;
  background: $paper;
  padding-bottom: 100px;
}
.date-bar {
  background: $paper-2;
  border-bottom: 1px solid $line;
  padding: 8px 0;
}
.date-tabs {
  display: flex;
  gap: 0;
  padding: 0 12px;
}
.date-tab {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 54px;
  padding: 8px 10px;
  border-radius: $radius-sm;
  cursor: pointer;
  &.active {
    background: rgba($court, .1);
    .date-weekday, .date-num { color: $court; font-weight: 700; }
  }
}
.date-weekday {
  font-size: 12px;
  color: $court-soft;
}
.date-num {
  font-family: $font-disp;
  font-size: 15px;
  font-weight: 600;
  color: $ink;
  margin-top: 2px;
}
.matrix-section {
  padding: 12px;
}
.cart-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: $paper-2;
  border-top: 1px solid $line-strong;
  padding: 12px 16px;
  padding-bottom: calc(12px + env(safe-area-inset-bottom));
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 50;
}
.cart-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.cart-count {
  font-size: 13px;
  color: #5a7a6a;
}
.cart-amount {
  font-size: 14px;
  color: $ink;
}
.price {
  font-family: $font-disp;
  font-size: 20px;
  font-weight: 800;
  color: $signal;
}
.cart-btn {
  background: $court;
  padding: 12px 28px;
  border-radius: $radius-md;
  cursor: pointer;
  text {
    color: #fff;
    font-size: 16px;
    font-weight: 600;
  }
}
</style>
