<template>
  <view class="page-order-list">
    <!-- 状态筛选 -->
    <view class="status-tabs">
      <view
        v-for="tab in tabs"
        :key="tab.value"
        class="status-tab"
        :class="{ active: activeTab === tab.value }"
        @click="activeTab = tab.value; fetchOrders()"
      >
        <text>{{ tab.label }}</text>
      </view>
    </view>

    <!-- 订单列表 -->
    <view v-if="orders.length" class="order-list">
      <view v-for="order in orders" :key="order.id" class="order-card" @click="goDetail(order.id)">
        <view class="order-head">
          <text class="order-no">{{ order.order_no }}</text>
          <text class="order-status" :style="{ color: getStatusColor(order.status) }">
            {{ getStatusLabel(order.status) }}
          </text>
        </view>
        <view class="order-slots">
          <text v-for="slot in order.slots" :key="slot.id" class="slot-tag">
            {{ slot.site_name }} {{ slot.slot_name }}
          </text>
        </view>
        <view class="order-foot">
          <text class="order-date">{{ order.date }}</text>
          <text class="order-amount">¥{{ (order.total_amount / 100).toFixed(2) }}</text>
        </view>
        <view class="order-actions" v-if="order.status === 'pending'">
          <view class="action-btn cancel" @click.stop="onCancel(order.id)">取消</view>
          <view class="action-btn pay" @click.stop="goPay(order.id)">去支付</view>
        </view>
      </view>
    </view>

    <EmptyState v-else text="暂无订单" sub="开始预订你的第一片场地吧" />
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from '@dcloudio/uni-app'
import { getOrderList, cancelOrder as apiCancel } from '@/api/endpoints'
import { getOrderStatusLabel, getOrderStatusColor } from '@/utils'
import EmptyState from '@/components/EmptyState.vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const orders = ref<any[]>([])
const activeTab = ref('')

const tabs = [
  { label: '全部', value: '' },
  { label: '待支付', value: 'pending' },
  { label: '已支付', value: 'paid' },
  { label: '已完成', value: 'completed' },
]

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  fetchOrders()
})

async function fetchOrders() {
  const res = await getOrderList(activeTab.value || undefined)
  if (res.code === 200) {
    orders.value = res.data?.list || []
  }
}

function goDetail(id: number) {
  uni.navigateTo({ url: `/pages/order-detail/order-detail?orderId=${id}` })
}

function goPay(id: number) {
  uni.navigateTo({ url: `/pages/order-detail/order-detail?orderId=${id}&autoPay=1` })
}

async function onCancel(id: number) {
  const res = await uni.showModal({ title: '确认取消?', content: '取消后不可恢复' })
  if (!res.confirm) return
  const r = await apiCancel(id)
  if (r.code === 200) {
    uni.showToast({ title: '已取消' })
    fetchOrders()
  }
}

function getStatusLabel(s: string) { return getOrderStatusLabel(s) }
function getStatusColor(s: string) { return getOrderStatusColor(s) }
</script>

<style lang="scss" scoped>
.page-order-list {
  min-height: 100vh;
  background: $paper;
}
.status-tabs {
  display: flex;
  background: $paper-2;
  border-bottom: 1px solid $line;
  padding: 8px 12px;
  gap: 4px;
}
.status-tab {
  padding: 8px 16px;
  border-radius: 100px;
  font-size: 13px;
  color: #5a7a6a;
  cursor: pointer;
  &.active {
    background: $court;
    color: #fff;
    font-weight: 600;
  }
}
.order-list { padding: 12px; display: flex; flex-direction: column; gap: 12px; }
.order-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 14px 16px;
  cursor: pointer;
}
.order-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}
.order-no { font-size: 13px; color: #5a7a6a; }
.order-status { font-size: 13px; font-weight: 600; }
.order-slots { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
.slot-tag {
  font-size: 12px;
  background: rgba($court, .08);
  color: $court;
  padding: 2px 8px;
  border-radius: 4px;
}
.order-foot {
  display: flex;
  justify-content: space-between;
}
.order-date { font-size: 13px; color: #5a7a6a; }
.order-amount { font-family: $font-disp; font-size: 16px; font-weight: 700; color: $ink; }
.order-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  justify-content: flex-end;
}
.action-btn {
  padding: 6px 16px;
  border-radius: 100px;
  font-size: 13px;
  cursor: pointer;
  &.cancel { border: 1px solid $line-strong; color: #5a7a6a; }
  &.pay { background: $court; color: #fff; font-weight: 600; }
}
</style>
