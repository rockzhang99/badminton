<template>
  <view class="empty-state">
    <text class="empty-icon">🏸</text>
    <text class="empty-text">{{ text }}</text>
    <text v-if="sub" class="empty-sub">{{ sub }}</text>
    <slot />
  </view>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  text?: string
  sub?: string
}>(), {
  text: '暂无数据',
})
</script>

<style lang="scss" scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
}
.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}
.empty-text {
  font-size: 16px;
  color: $ink;
  font-weight: 500;
}
.empty-sub {
  margin-top: 8px;
  font-size: 14px;
  color: #5a7a6a;
  text-align: center;
  line-height: 1.6;
}
</style>
