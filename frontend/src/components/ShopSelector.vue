<template>
  <view class="shop-selector">
    <view class="current-shop" @click="showPicker = true">
      <text class="shop-name">{{ currentShop?.name || '选择球馆' }}</text>
      <text class="arrow">▾</text>
    </view>
    <u-popup
      :show="showPicker"
      mode="bottom"
      round
      @close="showPicker = false"
    >
      <view class="picker-panel">
        <view class="picker-header">
          <text class="picker-title">选择门店</text>
          <text class="picker-close" @click="showPicker = false">关闭</text>
        </view>
        <view
          v-for="shop in shops"
          :key="shop.id"
          class="shop-item"
          :class="{ active: currentShop?.id === shop.id }"
          @click="onSelect(shop)"
        >
          <view class="shop-item-info">
            <text class="shop-item-name">{{ shop.name }}</text>
            <text class="shop-item-addr">{{ shop.address }}</text>
            <text class="shop-item-time">{{ shop.open_time }} - {{ shop.close_time }}</text>
          </view>
          <text v-if="currentShop?.id === shop.id" class="check-icon">✓</text>
        </view>
      </view>
    </u-popup>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useShopStore, type ShopItem } from '@/stores/shop'
import { useUserStore } from '@/stores/user'

const emit = defineEmits<{
  change: [shopId: number]
}>()

const shopStore = useShopStore()
const showPicker = ref(false)
const currentShop = ref<ShopItem | null>(null)

onMounted(async () => {
  await shopStore.fetchShops()
  currentShop.value = shopStore.currentShop
})

function onSelect(shop: ShopItem) {
  shopStore.selectShop(shop.id)
  currentShop.value = shop
  showPicker.value = false
  emit('change', shop.id)
}
</script>

<style lang="scss" scoped>
.shop-selector {
  padding: 0;
}
.current-shop {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}
.shop-name {
  font-family: $font-disp;
  font-size: 17px;
  font-weight: 700;
  color: #fff;
  letter-spacing: .03em;
}
.arrow {
  font-size: 12px;
  color: rgba(255,255,255,.7);
}
.picker-panel {
  padding: 0 0 env(safe-area-inset-bottom);
}
.picker-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 20px 14px;
  border-bottom: 1px solid $line;
}
.picker-title {
  font-family: $font-disp;
  font-size: 18px;
  font-weight: 700;
}
.picker-close {
  color: $court;
  font-size: 15px;
}
.shop-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid $line;
  cursor: pointer;
  &.active {
    background: rgba($court, .05);
  }
}
.shop-item-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.shop-item-name {
  font-family: $font-disp;
  font-size: 16px;
  font-weight: 600;
  color: $ink;
}
.shop-item-addr {
  font-size: 13px;
  color: #5a7a6a;
}
.shop-item-time {
  font-size: 12px;
  color: #8aa89a;
}
.check-icon {
  color: $court;
  font-size: 20px;
  font-weight: 700;
}
</style>
