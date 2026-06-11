<template>
  <view class="page-index">
    <!-- 自定义导航 -->
    <NavBar title="星羽暗夜">
      <template #right>
        <ShopSelector @change="onShopChange" />
      </template>
    </NavBar>

    <!-- 首页组件 -->
    <HomeView :shop-id="shopId" />
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import NavBar from '@/components/NavBar.vue'
import ShopSelector from '@/components/ShopSelector.vue'
import HomeView from '@/pages/home/home.vue'

const shopId = ref(0)

function onShopChange(id: number) {
  shopId.value = id
}
</script>

<style lang="scss" scoped>
.page-index {
  min-height: 100vh;
  background: $paper;
}
</style>
