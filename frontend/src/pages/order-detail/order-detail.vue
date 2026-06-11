<template>
  <view class="page-detail" v-if="order">
    <!-- 状态横幅 -->
    <view class="status-banner" :class="order.status">
      <text class="status-text">{{ getStatusLabel(order.status) }}</text>
      <text class="status-hint" v-if="order.status === 'pending'">请在 30 分钟内完成支付</text>
    </view>

    <!-- 订单信息 -->
    <view class="info-card">
      <view class="info-row">
        <text class="label">订单编号</text>
        <text class="value mono">{{ order.order_no }}</text>
      </view>
      <view class="info-row">
        <text class="label">预订日期</text>
        <text class="value">{{ order.date }}</text>
      </view>
      <view class="info-row">
        <text class="label">金额</text>
        <text class="value price">¥{{ (order.total_amount / 100).toFixed(2) }}</text>
      </view>
      <view class="info-row">
        <text class="label">支付方式</text>
        <text class="value">{{ order.payment_method === 'balance' ? '储值余额' : order.payment_method === 'wechat' ? '微信支付' : '-' }}</text>
      </view>
    </view>

    <!-- 时段明细 -->
    <view class="slot-card">
      <view class="card-title">时段明细</view>
      <view v-for="slot in order.slots" :key="slot.id" class="slot-detail">
        <text class="site-name">{{ slot.site_name }}</text>
        <text class="slot-time">{{ slot.slot_name }}</text>
        <text class="slot-price">¥{{ (slot.price / 100).toFixed(0) }}</text>
      </view>
    </view>

    <!-- 操作按钮 -->
    <view class="actions" v-if="order.status === 'pending'">
      <view class="btn-cancel" @click="onCancel">取消订单</view>
      <view class="btn-pay" @click="onPay">立即支付</view>
    </view>
  </view>

  <view v-else class="loading-box">
    <u-loading-icon />
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from '@dcloudio/uni-app'
import { getOrderDetail, cancelOrder as apiCancel } from '@/api/endpoints'
import { getOrderStatusLabel } from '@/utils'

const order = ref<any>(null)
const orderId = ref(0)

onMounted(() => {
  const pages = getCurrentPages()
  const page = pages[pages.length - 1]
  const options = (page as any).$page?.options || {}
  orderId.value = parseInt(options.orderId)

  fetchDetail()
})

async function fetchDetail() {
  const res = await getOrderDetail(orderId.value)
  if (res.code === 200) order.value = res.data
}

async function onCancel() {
  const r = await uni.showModal({ title: '确认取消?', content: '取消后不可恢复' })
  if (!r.confirm) return
  const res = await apiCancel(orderId.value)
  if (res.code === 200) {
    uni.showToast({ title: '已取消' })
    fetchDetail()
  }
}

function onPay() {
  uni.redirectTo({ url: `/pages/confirm/confirm?orderId=${orderId.value}` })
}

function getStatusLabel(s: string) { return getOrderStatusLabel(s) }
</script>

<style lang="scss" scoped>
.page-detail {
  min-height: 100vh;
  background: $paper;
  padding: 14px;
}
.status-banner {
  padding: 20px;
  border-radius: $radius-lg;
  text-align: center;
  margin-bottom: 14px;
  &.pending { background: $warn-bg; }
  &.paid, &.completed { background: $ok-bg; }
  &.cancelled, &.refunded { background: $booked; }
}
.status-text {
  font-family: $font-disp;
  font-size: 20px;
  font-weight: 700;
  display: block;
}
.status-hint { font-size: 13px; color: $warn-ink; margin-top: 4px; display: block; }
.info-card, .slot-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 16px 18px;
  margin-bottom: 14px;
}
.card-title {
  font-family: $font-disp;
  font-size: 15px;
  font-weight: 700;
  margin-bottom: 12px;
}
.info-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px dashed $line;
  &:last-child { border-bottom: none; }
}
.label { font-size: 14px; color: #5a7a6a; }
.value { font-size: 14px; color: $ink; font-weight: 500; }
.mono { font-family: $font-mono; font-size: 12px; }
.price { font-family: $font-disp; font-weight: 700; color: $signal; }
.slot-detail {
  display: flex;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px dashed $line;
  align-items: center;
  &:last-child { border-bottom: none; }
}
.site-name { color: $court; font-weight: 600; font-size: 14px; }
.slot-time { color: $ink; font-size: 14px; flex: 1; }
.slot-price { font-family: $font-disp; color: $signal; font-weight: 700; }
.actions {
  display: flex;
  gap: 12px;
}
.btn-cancel {
  flex: 1;
  padding: 14px;
  border-radius: $radius-md;
  border: 1px solid $line-strong;
  text-align: center;
  color: #5a7a6a;
  font-size: 16px;
  cursor: pointer;
}
.btn-pay {
  flex: 1;
  padding: 14px;
  border-radius: $radius-md;
  background: $court;
  text-align: center;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}
.loading-box {
  display: flex;
  justify-content: center;
  padding-top: 100px;
}
</style>
