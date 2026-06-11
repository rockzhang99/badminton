<template>
  <view class="matrix-wrap">
    <!-- 图例 -->
    <view class="legend">
      <view class="legend-item">
        <view class="swatch free" />
        <text>可订</text>
      </view>
      <view class="legend-item">
        <view class="swatch selected" />
        <text>已选</text>
      </view>
      <view class="legend-item">
        <view class="swatch booked" />
        <text>已订</text>
      </view>
    </view>

    <!-- 矩阵 -->
    <scroll-view scroll-x class="matrix-scroll" v-if="matrix">
      <view class="matrix-grid">
        <!-- 表头 -->
        <view class="matrix-header">
          <view class="mh time-hd">时段</view>
          <view v-for="site in matrix.sites" :key="site.id" class="mh">
            {{ site.name }}
          </view>
        </view>

        <!-- 每一行（每个时段） -->
        <view v-for="slot in matrix.matrix" :key="slot.slot_id" class="matrix-row">
          <view class="mt slot-label">
            <text class="slot-time">{{ slot.slot_name }}</text>
          </view>
          <view v-for="siteData in slot.sites" :key="siteData.site_id">
            <view
              v-if="siteData.booked"
              class="cell booked"
            >
              <text>已订</text>
            </view>
            <view
              v-else
              class="cell"
              :class="{ selected: isSelected(siteData.site_id, slot.slot_id) }"
              @click="onToggle(siteData, slot)"
            >
              <text class="cell-price">¥{{ siteData.price / 100 }}</text>
            </view>
          </view>
        </view>
      </view>
    </scroll-view>

    <view v-else-if="loading" class="loading-box">
      <u-loading-icon />
      <text>加载中...</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { useBookingStore } from '@/stores/booking'

const props = defineProps<{
  matrix: any
  loading: boolean
  date: string
}>()

const bookingStore = useBookingStore()

function isSelected(siteId: number, slotId: number): boolean {
  return bookingStore.isSelected(siteId, slotId)
}

function onToggle(siteData: any, slot: any) {
  bookingStore.toggleSlot(
    siteData.site_id,
    siteData.site_name,
    slot.slot_id,
    slot.slot_name,
    props.date,
    siteData.price,
  )
}
</script>

<style lang="scss" scoped>
.matrix-wrap {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 14px;
}
.legend {
  display: flex;
  gap: 18px;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 1px dashed $line;
}
.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #5a7a6a;
}
.swatch {
  width: 14px;
  height: 14px;
  border-radius: 4px;
  &.free { background: $free; }
  &.selected { background: $court; }
  &.booked { background: $booked; }
}
.matrix-scroll {
  width: 100%;
}
.matrix-grid {
  min-width: 480px;
}
.matrix-header {
  display: grid;
  grid-template-columns: 56px repeat(auto-fit, minmax(64px, 1fr));
  gap: 4px;
  margin-bottom: 4px;
}
.mh {
  font-size: 11px;
  color: $court;
  text-align: center;
  padding: 4px 0;
  font-weight: 600;
}
.time-hd {
  text-align: left;
  padding-left: 8px;
}
.matrix-row {
  display: grid;
  grid-template-columns: 56px repeat(auto-fit, minmax(64px, 1fr));
  gap: 4px;
  margin-bottom: 4px;
}
.slot-label {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 6px;
}
.slot-time {
  font-size: 11px;
  color: #5a7a6a;
}
.cell {
  height: 38px;
  border-radius: $radius-sm;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  cursor: pointer;
  transition: all .12s;
  border: 1px solid transparent;
  background: $free;
  color: #2a4a3c;
  &:active {
    transform: scale(.94);
  }
  &.selected {
    background: $court;
    color: #fff;
    border-color: $court;
    font-weight: 600;
  }
  &.booked {
    background: $booked;
    color: #b0a89a;
    text-decoration: line-through;
    cursor: not-allowed;
  }
}
.cell-price {
  font-weight: 600;
}
.loading-box {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px;
  color: #5a7a6a;
  font-size: 14px;
}
</style>
