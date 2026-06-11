<template>
  <view class="page-home">
    <!-- 门店信息卡片 -->
    <view class="shop-card" v-if="shopStore.currentShop">
      <view class="shop-card-top">
        <view class="shop-info">
          <text class="shop-name">{{ shopStore.currentShop.name }}</text>
          <text class="shop-addr">{{ shopStore.currentShop.address }}</text>
          <text class="shop-time">营业 {{ shopStore.currentShop.open_time }} - {{ shopStore.currentShop.close_time }}</text>
        </view>
        <view class="shop-tags" v-if="parsedTags.length">
          <text v-for="tag in parsedTags.slice(0, 3)" :key="tag" class="tag">{{ tag }}</text>
        </view>
      </view>
    </view>

    <!-- 本周剩余概览 -->
    <view class="section" v-if="shopStore.weekSurplus.length">
      <view class="section-head">
        <text class="section-title">未来一周</text>
        <text class="section-desc" @click="goBooking">查看更多 →</text>
      </view>
      <WeekStrip
        :items="shopStore.weekSurplus"
        :selected="selectedDate"
        @select="onDateSelect"
      />
    </view>

    <!-- 快捷入口 -->
    <view class="section">
      <view class="section-head">
        <text class="section-title">快捷操作</text>
      </view>
      <view class="quick-actions">
        <view class="action-card" @click="goBooking">
          <text class="action-icon">🎯</text>
          <text class="action-label">预订场地</text>
        </view>
        <view class="action-card" @click="goVoucher">
          <text class="action-icon">💰</text>
          <text class="action-label">储值中心</text>
        </view>
        <view class="action-card" @click="goOrders">
          <text class="action-icon">📋</text>
          <text class="action-label">我的订单</text>
        </view>
        <view class="action-card" @click="goProfile">
          <text class="action-icon">👤</text>
          <text class="action-label">个人中心</text>
        </view>
      </view>
    </view>

    <!-- 关于 -->
    <view class="about-block">
      <text class="about-name">星羽暗夜</text>
      <text class="about-sub">Dark Night · 让每一次挥拍都值得期待</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useShopStore } from '@/stores/shop'
import { useBookingStore } from '@/stores/booking'
import { useUserStore } from '@/stores/user'
import { formatDate } from '@/utils'
import WeekStrip from '@/components/WeekStrip.vue'

const props = defineProps<{ shopId: number }>()
const shopStore = useShopStore()
const bookingStore = useBookingStore()
const userStore = useUserStore()

const selectedDate = ref(formatDate(new Date()))

const parsedTags = computed(() => {
  try {
    return JSON.parse(shopStore.currentShop?.tags || '[]')
  } catch { return [] }
})

watch(() => props.shopId, (id) => {
  if (id) shopStore.selectShop(id)
})

function onDateSelect(date: string) {
  selectedDate.value = date
  goBooking()
}

function goBooking() {
  const shopId = shopStore.currentShopId
  if (!shopId) {
    uni.showToast({ title: '请先选择门店', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: `/pages/booking/booking?shopId=${shopId}&date=${selectedDate.value}`
  })
}

function goVoucher() {
  uni.navigateTo({ url: '/pages/voucher/voucher' })
}

function goOrders() {
  uni.switchTab({ url: '/pages/order-list/order-list' })
}

function goProfile() {
  uni.switchTab({ url: '/pages/mine/mine' })
}
</script>

<style lang="scss" scoped>
.page-home {
  padding: 0 16px 30px;
}
.shop-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 16px 18px;
  margin: 14px 0;
}
.shop-name {
  font-family: $font-disp;
  font-size: 18px;
  font-weight: 700;
  color: $ink;
  display: block;
}
.shop-addr {
  font-size: 13px;
  color: #5a7a6a;
  display: block;
  margin-top: 4px;
}
.shop-time {
  font-size: 12px;
  color: $court-soft;
  display: block;
  margin-top: 2px;
}
.shop-tags {
  display: flex;
  gap: 6px;
  margin-top: 10px;
  flex-wrap: wrap;
}
.tag {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 100px;
  background: rgba($court, .08);
  color: $court;
}
.section {
  margin-top: 22px;
}
.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.section-title {
  font-family: $font-disp;
  font-size: 17px;
  font-weight: 700;
}
.section-desc {
  font-size: 13px;
  color: $court;
}
.quick-actions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}
.action-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-md;
  padding: 16px 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  &:active { background: rgba($court, .05); }
}
.action-icon { font-size: 28px; }
.action-label { font-size: 12px; color: $ink; font-weight: 500; }
.about-block {
  margin-top: 30px;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}
.about-name {
  font-family: $font-disp;
  font-size: 20px;
  font-weight: 800;
  color: $ink;
  letter-spacing: .04em;
}
.about-sub {
  font-size: 13px;
  color: $court-soft;
  margin-top: 4px;
}
</style>
