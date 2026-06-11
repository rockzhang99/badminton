<template>
  <scroll-view scroll-x class="week-strip" :show-scrollbar="false">
    <view class="week-inner">
      <view
        v-for="item in items"
        :key="item.date"
        class="day-chip"
        :class="{ active: item.date === selected, today: item.is_today }"
        @click="$emit('select', item.date)"
      >
        <text class="day-weekday">{{ item.weekday }}</text>
        <text class="day-date">{{ formatDayDate(item.date) }}</text>
        <text class="day-surplus" :class="{ urgent: item.available <= 4 }">
          {{ item.available <= 0 ? '满' : `剩${item.available}` }}
        </text>
      </view>
    </view>
  </scroll-view>
</template>

<script setup lang="ts">
defineProps<{
  items: any[]
  selected: string
}>()

defineEmits<{
  select: [date: string]
}>()

function formatDayDate(dateStr: string): string {
  const parts = dateStr.split('-')
  return `${parseInt(parts[1])}/${parseInt(parts[2])}`
}
</script>

<style lang="scss" scoped>
.week-strip {
  width: 100%;
  white-space: nowrap;
}
.week-inner {
  display: flex;
  gap: 10px;
  padding: 4px 0;
}
.day-chip {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 62px;
  padding: 10px 12px;
  border-radius: $radius-md;
  background: $paper-2;
  border: 1px solid $line;
  cursor: pointer;
  transition: all .15s;
  &.active {
    background: $court;
    border-color: $court;
    .day-weekday, .day-date, .day-surplus { color: #fff; }
  }
  &.today:not(.active) {
    border-color: $court-soft;
  }
}
.day-weekday {
  font-size: 12px;
  color: $court-soft;
}
.day-date {
  font-family: $font-disp;
  font-size: 16px;
  font-weight: 700;
  color: $ink;
  margin: 2px 0;
}
.day-surplus {
  font-size: 11px;
  color: $court;
  &.urgent { color: $signal; }
}
</style>
