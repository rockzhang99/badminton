<template>
  <view class="page-mine">
    <NavBar title="我的" />

    <!-- 用户卡片 -->
    <view class="user-card" @click="goLogin" v-if="!userStore.isLoggedIn">
      <view class="avatar-placeholder">🏸</view>
      <text class="login-hint">点击登录</text>
    </view>

    <view class="user-card" v-else>
      <view class="avatar-box" @click="editProfile">
        <image v-if="userStore.avatar" :src="userStore.avatar" class="avatar" mode="aspectFill" />
        <text v-else class="avatar-placeholder">{{ userStore.nickname.charAt(0) }}</text>
      </view>
      <view class="user-info">
        <text class="user-name">{{ userStore.nickname }}</text>
        <text class="user-balance">储值余额 ¥{{ userStore.balanceYuan }}</text>
      </view>
    </view>

    <!-- 运动统计 -->
    <view class="stats-card" v-if="userStore.isLoggedIn">
      <view class="stat">
        <text class="stat-num">{{ userStore.totalPlays }}</text>
        <text class="stat-label">场次</text>
      </view>
      <view class="stat">
        <text class="stat-num">{{ userStore.totalDuration }}</text>
        <text class="stat-label">小时</text>
      </view>
      <view class="stat">
        <text class="stat-num">{{ userStore.totalDays }}</text>
        <text class="stat-label">天数</text>
      </view>
    </view>

    <!-- 菜单 -->
    <view class="menu-card">
      <view class="menu-item" @click="goVoucher">
        <text>储值中心</text>
        <text class="arrow">›</text>
      </view>
      <view class="menu-item" @click="goReservations">
        <text>我的预约</text>
        <text class="arrow">›</text>
      </view>
      <view class="menu-item" @click="goFeedback">
        <text>意见反馈</text>
        <text class="arrow">›</text>
      </view>
      <view class="menu-item" @click="goSettings">
        <text>设置</text>
        <text class="arrow">›</text>
      </view>
    </view>

    <view class="logout-btn" v-if="userStore.isLoggedIn" @click="onLogout">
      <text>退出登录</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { useUserStore } from '@/stores/user'
import NavBar from '@/components/NavBar.vue'

const userStore = useUserStore()

function goLogin() {
  uni.navigateTo({ url: '/pages/login/login' })
}
function editProfile() {
  uni.showToast({ title: '资料编辑（开发中）' })
}
function goVoucher() {
  uni.navigateTo({ url: '/pages/voucher/voucher' })
}
function goReservations() {
  uni.showToast({ title: '预约列表（开发中）' })
}
function goFeedback() {
  uni.navigateTo({ url: '/pages/feedback/feedback' })
}
function goSettings() {
  uni.navigateTo({ url: '/pages/settings/settings' })
}
function onLogout() {
  userStore.logout()
}
</script>

<style lang="scss" scoped>
.page-mine {
  min-height: 100vh;
  background: $paper;
}
.user-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 30px 20px;
  background: $paper-2;
  border-bottom: 1px solid $line;
}
.avatar-box {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  overflow: hidden;
  background: rgba($court, .1);
  display: flex;
  align-items: center;
  justify-content: center;
}
.avatar {
  width: 100%;
  height: 100%;
}
.avatar-placeholder {
  font-size: 28px;
}
.login-hint {
  color: $court;
  font-size: 16px;
}
.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.user-name {
  font-family: $font-disp;
  font-size: 18px;
  font-weight: 700;
  color: $ink;
}
.user-balance {
  font-size: 14px;
  color: $court;
}
.stats-card {
  display: flex;
  background: $paper-2;
  border-bottom: 1px solid $line;
  padding: 20px;
  gap: 0;
}
.stat {
  flex: 1;
  text-align: center;
}
.stat-num {
  font-family: $font-disp;
  font-size: 26px;
  font-weight: 800;
  color: $court;
  display: block;
}
.stat-label {
  font-size: 12px;
  color: $court-soft;
  margin-top: 2px;
}
.menu-card {
  background: $paper-2;
  margin: 14px;
  border-radius: $radius-lg;
  border: 1px solid $line;
  overflow: hidden;
}
.menu-item {
  display: flex;
  justify-content: space-between;
  padding: 16px 18px;
  border-bottom: 1px solid $line;
  cursor: pointer;
  font-size: 15px;
  &:last-child { border-bottom: none; }
}
.arrow {
  color: #ccc;
  font-size: 18px;
}
.logout-btn {
  margin: 30px 14px;
  padding: 14px;
  text-align: center;
  border-radius: $radius-md;
  border: 1px solid $signal;
  cursor: pointer;
  text {
    color: $signal;
    font-size: 15px;
  }
}
</style>
