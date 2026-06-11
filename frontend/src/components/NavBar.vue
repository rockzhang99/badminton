<template>
  <view class="navbar" :style="{ paddingTop: statusBarHeight + 'px' }">
    <view class="navbar-inner">
      <view class="navbar-left" @click="goBack" v-if="showBack">
        <text class="back-icon">‹</text>
      </view>
      <view class="navbar-title">
        <text class="title-text">{{ title }}</text>
      </view>
      <view class="navbar-right">
        <slot name="right" />
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from '@dcloudio/uni-app'

const props = withDefaults(defineProps<{
  title?: string
  showBack?: boolean
}>(), {
  title: '星羽暗夜',
  showBack: false,
})

const statusBarHeight = ref(20)

onMounted(() => {
  const info = uni.getSystemInfoSync()
  statusBarHeight.value = info.statusBarHeight || 20
})

function goBack() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.navbar {
  background: $court;
  position: sticky;
  top: 0;
  z-index: 100;
}
.navbar-inner {
  height: 48px;
  display: flex;
  align-items: center;
  padding: 0 16px;
  position: relative;
}
.navbar-left {
  width: 40px;
  flex-shrink: 0;
}
.back-icon {
  font-size: 28px;
  color: #fff;
  font-weight: 300;
  line-height: 1;
}
.navbar-title {
  flex: 1;
  text-align: center;
}
.title-text {
  font-family: $font-disp;
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  letter-spacing: .04em;
}
.navbar-right {
  width: 40px;
  flex-shrink: 0;
  display: flex;
  justify-content: flex-end;
}
</style>
