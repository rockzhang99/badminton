<template>
  <view class="page-voucher">
    <!-- 余额卡片 -->
    <view class="balance-card">
      <text class="balance-label">储值余额</text>
      <text class="balance-num">¥{{ userStore.balanceYuan }}</text>
      <view class="recharge-btn" @click="onRecharge">
        <text>充值</text>
      </view>
    </view>

    <!-- 储值券列表（占位） -->
    <view class="section">
      <text class="section-title">储值券</text>
      <EmptyState text="暂无储值券" sub="完成预订获得优惠券" />
    </view>
  </view>
</template>

<script setup lang="ts">
import { useUserStore } from '@/stores/user'
import EmptyState from '@/components/EmptyState.vue'

const userStore = useUserStore()

function onRecharge() {
  uni.showToast({ title: '充值功能开发中', icon: 'none' })
}
</script>

<style lang="scss" scoped>
.page-voucher {
  min-height: 100vh;
  background: $paper;
  padding: 14px;
}
.balance-card {
  background: linear-gradient(135deg, $court, darken($court, 10%));
  border-radius: $radius-lg;
  padding: 24px;
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.balance-label {
  font-size: 14px;
  color: rgba(255,255,255,.8);
}
.balance-num {
  font-family: $font-disp;
  font-size: 36px;
  font-weight: 800;
  color: #fff;
}
.recharge-btn {
  background: rgba(255,255,255,.2);
  padding: 10px 28px;
  border-radius: 100px;
  cursor: pointer;
  text {
    color: #fff;
    font-size: 15px;
    font-weight: 600;
  }
}
.section {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 16px;
}
.section-title {
  font-family: $font-disp;
  font-size: 16px;
  font-weight: 700;
}
</style>
