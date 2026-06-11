<template>
  <view class="page-settings">
    <view class="setting-card">
      <view class="setting-item" @click="clearCache">
        <text>清除缓存</text>
        <text class="arrow">›</text>
      </view>
    </view>

    <view class="about-card">
      <text class="about-name">星羽暗夜</text>
      <text class="about-ver">Dark Night v1.0.0</text>
      <text class="about-desc">羽毛球场地预订平台</text>
      <text class="about-desc">让每一次挥拍都值得期待</text>
    </view>
  </view>
</template>

<script setup lang="ts">
function clearCache() {
  uni.clearStorage()
  uni.showToast({ title: '缓存已清除' })
}
</script>

<style lang="scss" scoped>
.page-settings {
  min-height: 100vh;
  background: $paper;
  padding: 14px;
}
.setting-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  overflow: hidden;
}
.setting-item {
  display: flex;
  justify-content: space-between;
  padding: 16px 18px;
  cursor: pointer;
  font-size: 15px;
}
.arrow { color: #ccc; font-size: 18px; }
.about-card {
  margin-top: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30px;
}
.about-name {
  font-family: $font-disp;
  font-size: 22px;
  font-weight: 800;
  color: $ink;
}
.about-ver {
  font-size: 13px;
  color: $court;
  margin-top: 4px;
}
.about-desc {
  font-size: 13px;
  color: $court-soft;
  margin-top: 4px;
}
</style>
