<template>
  <view class="page-confirm">
    <!-- 订单摘要 -->
    <view class="confirm-card">
      <view class="card-head">
        <text class="card-title">订单详情</text>
      </view>
      <view class="shop-row">
        <text class="label">球馆</text>
        <text class="value">{{ shopStore.currentShop?.name }}</text>
      </view>
      <view class="date-row">
        <text class="label">日期</text>
        <text class="value">{{ bookingStore.selectedDate }}</text>
      </view>
      <view class="slots-list">
        <text class="label">时段</text>
        <view class="slot-items">
          <view v-for="slot in bookingStore.selectedSlots" :key="`${slot.site_id}-${slot.slot_id}`" class="slot-item">
            <text class="site">{{ slot.site_name }}</text>
            <text class="time">{{ slot.slot_name }}</text>
            <text class="price">¥{{ (slot.price / 100).toFixed(0) }}</text>
          </view>
        </view>
      </view>
      <view class="total-row">
        <text class="label">合计</text>
        <text class="total-price">¥{{ bookingStore.totalAmountYuan }}</text>
      </view>
    </view>

    <!-- 支付方式 -->
    <view class="pay-card">
      <view class="card-head">
        <text class="card-title">支付方式</text>
      </view>
      <view class="pay-option" @click="payMethod = 'balance'">
        <view class="pay-radio" :class="{ checked: payMethod === 'balance' }" />
        <view class="pay-info">
          <text class="pay-label">储值余额</text>
          <text class="pay-balance">余额 ¥{{ userStore.balanceYuan }}</text>
        </view>
      </view>
      <view class="pay-option" @click="payMethod = 'wechat'">
        <view class="pay-radio" :class="{ checked: payMethod === 'wechat' }" />
        <view class="pay-info">
          <text class="pay-label">微信支付</text>
        </view>
      </view>
    </view>

    <!-- 提交 -->
    <view class="submit-area">
      <view class="submit-btn" @click="onSubmit" :class="{ disabled: submitting }">
        <text>{{ submitting ? '处理中...' : payMethod === 'balance' ? '余额支付' : '微信支付' }}</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from '@dcloudio/uni-app'
import { useBookingStore } from '@/stores/booking'
import { useShopStore } from '@/stores/shop'
import { useUserStore } from '@/stores/user'
import { addOrder, balancePay, wxPay } from '@/api/endpoints'
import { generateIdempotentKey } from '@/utils'

const bookingStore = useBookingStore()
const shopStore = useShopStore()
const userStore = useUserStore()

const payMethod = ref<'balance' | 'wechat'>('balance')
const submitting = ref(false)

onMounted(() => {
  if (bookingStore.slotCount === 0) {
    uni.showToast({ title: '请先选择场地', icon: 'none' })
    setTimeout(() => uni.navigateBack(), 1000)
  }
})

async function onSubmit() {
  if (submitting.value || bookingStore.slotCount === 0) return
  submitting.value = true

  try {
    // 1. 创建订单
    const orderData = {
      shop_id: shopStore.currentShopId,
      date: bookingStore.selectedDate,
      slots: bookingStore.selectedSlots.map(s => ({
        site_id: s.site_id,
        slot_id: s.slot_id,
        date: s.date,
      })),
      idempotent_key: generateIdempotentKey(),
    }

    const orderRes = await addOrder(orderData)
    if (orderRes.code !== 200) {
      uni.showToast({ title: orderRes.msg, icon: 'none' })
      return
    }

    const orderId = orderRes.data.order_id

    // 2. 支付
    if (payMethod.value === 'balance') {
      const payRes = await balancePay(orderId)
      if (payRes.code === 200) {
        userStore.setBalance(payRes.data ? payRes.data.balance || 0 : 0)
        uni.showToast({ title: '支付成功' })
        bookingStore.clearSelection()
        setTimeout(() => {
          uni.redirectTo({ url: `/pages/order-detail/order-detail?orderId=${orderId}` })
        }, 1000)
      } else {
        uni.showToast({ title: payRes.msg, icon: 'none' })
      }
    } else {
      const payRes = await wxPay(orderId)
      if (payRes.code === 200) {
        // 调起微信支付
        // #ifdef MP-WEIXIN
        wx.requestPayment({
          timeStamp: payRes.data.timeStamp,
          nonceStr: payRes.data.nonceStr,
          package: payRes.data.package,
          signType: payRes.data.signType,
          paySign: payRes.data.paySign,
          success: () => {
            uni.showToast({ title: '支付成功' })
            bookingStore.clearSelection()
            setTimeout(() => {
              uni.redirectTo({ url: `/pages/order-detail/order-detail?orderId=${orderId}` })
            }, 1000)
          },
          fail: () => {
            uni.showToast({ title: '支付取消', icon: 'none' })
            setTimeout(() => {
              uni.redirectTo({ url: `/pages/order-detail/order-detail?orderId=${orderId}` })
            }, 1000)
          },
        })
        // #endif
        // #ifdef H5
        uni.showToast({ title: '微信支付已发起' })
        // #endif
      } else {
        uni.showToast({ title: payRes.msg, icon: 'none' })
      }
    }
  } catch (e: any) {
    uni.showToast({ title: e.message || '操作失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.page-confirm {
  min-height: 100vh;
  background: $paper;
  padding: 14px;
}
.confirm-card, .pay-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 16px 18px;
  margin-bottom: 14px;
}
.card-head {
  margin-bottom: 14px;
}
.card-title {
  font-family: $font-disp;
  font-size: 16px;
  font-weight: 700;
}
.shop-row, .date-row, .total-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px dashed $line;
}
.label { font-size: 14px; color: #5a7a6a; }
.value { font-size: 14px; color: $ink; font-weight: 500; }
.slots-list {
  padding: 10px 0;
  border-bottom: 1px dashed $line;
}
.slot-items { margin-top: 8px; display: flex; flex-direction: column; gap: 6px; }
.slot-item {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 14px;
}
.site { color: $court; font-weight: 600; }
.time { color: $ink; }
.price { font-family: $font-disp; color: $signal; font-weight: 700; margin-left: auto; }
.total-price {
  font-family: $font-disp;
  font-size: 22px;
  font-weight: 800;
  color: $signal;
}
.pay-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 0;
  border-bottom: 1px solid $line;
  cursor: pointer;
  &:last-child { border-bottom: none; }
}
.pay-radio {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 2px solid $line-strong;
  &.checked { border-color: $court; background: $court; }
}
.pay-info { flex: 1; }
.pay-label { font-size: 15px; font-weight: 500; }
.pay-balance { display: block; font-size: 12px; color: $court-soft; margin-top: 2px; }
.submit-area {
  margin-top: 10px;
  padding: 0 0 env(safe-area-inset-bottom);
}
.submit-btn {
  background: $court;
  padding: 14px;
  border-radius: $radius-md;
  text-align: center;
  cursor: pointer;
  &.disabled { opacity: .6; }
  text {
    color: #fff;
    font-size: 17px;
    font-weight: 600;
  }
}
</style>
