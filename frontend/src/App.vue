<template>
  <view class="app-root">
    <router-view />
  </view>
</template>

<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'
import { useUserStore } from '@/stores/user'
import { useEnumStore } from '@/stores/enum'

onLaunch(async () => {
  console.log('[Dark Night] App launch')
  // 恢复登录态
  const userStore = useUserStore()
  if (userStore.token) {
    try {
      await userStore.fetchUserInfo()
    } catch {
      userStore.logout()
    }
  }
  // 预加载时段枚举
  const enumStore = useEnumStore()
  enumStore.fetchTimeSlots()
})
</script>

<style lang="scss">
.app-root {
  min-height: 100vh;
  background: $paper;
  color: $ink;
  font-family: $font-body;
  font-size: 16px;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}

// 全局背景网格（球场界线感）
page {
  background: $paper;
  background-image:
    linear-gradient($line 1px, transparent 1px),
    linear-gradient(90deg, $line 1px, transparent 1px);
  background-size: 46px 46px;
}

// 选择色
::selection {
  background: $court;
  color: #fff;
}

// 重置一些默认样式
view, text, image, scroll-view, swiper, swiper-item {
  box-sizing: border-box;
}
</style>
