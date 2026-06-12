<template>
  <view class="admin-dash">
    <!-- 顶栏 -->
    <view class="header">
      <text class="header-title">📊 管理仪表盘</text>
      <text class="header-user">{{ adminStore.username }}</text>
      <text class="header-logout" @click="handleLogout">退出</text>
    </view>

    <!-- 统计卡片 -->
    <view class="stats-row" v-if="dashboard">
      <view class="stat-card stat-users">
        <text class="stat-num">{{ dashboard.users }}</text>
        <text class="stat-label">注册用户</text>
      </view>
      <view class="stat-card stat-shops">
        <text class="stat-num">{{ dashboard.shops }}</text>
        <text class="stat-label">门店数</text>
      </view>
      <view class="stat-card stat-orders">
        <text class="stat-num">{{ dashboard.orders }}</text>
        <text class="stat-label">订单数</text>
      </view>
      <view class="stat-card stat-revenue">
        <text class="stat-num">¥{{ (dashboard.revenue / 100).toFixed(2) }}</text>
        <text class="stat-label">总收入</text>
      </view>
    </view>

    <!-- 操作按钮区 -->
    <view class="actions">
      <button class="action-btn btn-seed" :loading="seeding" @click="handleSeed">
        🌱 初始化种子数据
      </button>
      <button class="action-btn btn-refresh" :loading="refreshing" @click="fetchData">
        🔄 刷新数据
      </button>
    </view>

    <!-- ==================== 门店管理 ==================== -->
    <view class="section">
      <view class="section-head">
        <text class="section-title">门店列表</text>
        <text class="section-count">{{ shops.length }} 家</text>
        <button class="btn-add" @click="openCreate">+ 新增门店</button>
      </view>

      <view v-if="shops.length === 0 && !loading" class="empty-state">
        <text>暂无门店数据，请先初始化种子数据或手动添加</text>
      </view>

      <scroll-view scroll-y class="shop-list" v-if="shops.length > 0">
        <view class="shop-item" v-for="shop in shops" :key="shop.id">
          <!-- 展示态 -->
          <view v-if="editingId !== shop.id" class="shop-display">
            <view class="shop-main">
              <view class="shop-name-row">
                <text class="shop-name">{{ shop.name }}</text>
                <text class="shop-active" :class="{ active: shop.is_active }">
                  {{ shop.is_active ? '营业中' : '已停业' }}
                </text>
              </view>
              <text class="shop-addr">{{ shop.address || '未填写地址' }}</text>
              <view class="shop-meta-row">
                <text class="shop-time">📞 {{ shop.phone || '未填' }}</text>
                <text class="shop-time">🕐 {{ shop.open_time }} - {{ shop.close_time }}</text>
              </view>
              <text class="shop-desc">{{ shop.description || '' }}</text>
            </view>
            <view class="shop-actions">
              <button class="btn-edit" @click="startEdit(shop)">✏️ 编辑</button>
              <button class="btn-del" @click="confirmDelete(shop)">🗑️ 删除</button>
            </view>
          </view>

          <!-- 编辑态 -->
          <view v-else class="shop-edit">
            <view class="edit-grid">
              <view class="form-item full">
                <text class="form-label">门店名称 *</text>
                <input class="form-input" v-model="editForm.name" placeholder="如: 星羽暗夜 · XX分馆" />
              </view>
              <view class="form-item full">
                <text class="form-label">地址</text>
                <input class="form-input" v-model="editForm.address" placeholder="详细地址" />
              </view>
              <view class="form-item half">
                <text class="form-label">电话</text>
                <input class="form-input" v-model="editForm.phone" placeholder="联系电话" />
              </view>
              <view class="form-item half">
                <text class="form-label">排序</text>
                <input class="form-input" type="number" v-model.number="editForm.sort_order" />
              </view>
              <view class="form-item half">
                <text class="form-label">开门时间</text>
                <input class="form-input" v-model="editForm.open_time" placeholder="08:00" />
              </view>
              <view class="form-item half">
                <text class="form-label">关门时间</text>
                <input class="form-input" v-model="editForm.close_time" placeholder="22:00" />
              </view>
              <view class="form-item full">
                <text class="form-label">描述</text>
                <textarea class="form-textarea" v-model="editForm.description" placeholder="门店介绍..." />
              </view>
              <view class="form-item half">
                <text class="form-label">设施（逗号分隔）</text>
                <input class="form-input" v-model="editForm.facilities" placeholder="淋浴间,休息区,WiFi" />
              </view>
              <view class="form-item half">
                <text class="form-label">标签（逗号分隔）</text>
                <input class="form-input" v-model="editForm.tags" placeholder="专业场地,交通便利" />
              </view>
            </view>
            <view class="edit-btns">
              <button class="btn-save" :loading="saving" @click="handleSave">💾 保存</button>
              <button class="btn-cancel" @click="cancelEdit">取消</button>
            </view>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- 新增弹窗 -->
    <view class="modal-mask" v-if="showCreate" @click.self="showCreate = false">
      <view class="modal-content">
        <text class="modal-title">新增门店</text>
        <view class="edit-grid modal-body">
          <view class="form-item full">
            <text class="form-label">门店名称 *</text>
            <input class="form-input" v-model="createForm.name" placeholder="如: 星羽暗夜 · XX分馆" focus />
          </view>
          <view class="form-item full">
            <text class="form-label">地址</text>
            <input class="form-input" v-model="createForm.address" placeholder="详细地址" />
          </view>
          <view class="form-item half">
            <text class="form-label">电话</text>
            <input class="form-input" v-model="createForm.phone" />
          </view>
          <view class="form-item half">
            <text class="form-label">开门/关门</text>
            <view style="display:flex;gap:8rpx;flex:1;">
              <input class="form-input" style="flex:1" v-model="createForm.open_time" placeholder="08:00" />
              <input class="form-input" style="flex:1" v-model="createForm.close_time" placeholder="22:00" />
            </view>
          </view>
          <view class="form-item full">
            <text class="form-label">描述</text>
            <textarea class="form-textarea" v-model="createForm.description" placeholder="门店介绍..." />
          </view>
        </view>
        <view class="edit-btns">
          <button class="btn-save" :loading="saving" @click="handleCreate">创建</button>
          <button class="btn-cancel" @click="showCreate = false">取消</button>
        </view>
      </view>
    </view>

    <!-- 底部信息 -->
    <view class="footer">
      <text>星羽暗夜 · Dark Night 管理后台 v1.0</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import {
  getDashboard, getAdminShops, seedData,
  createShop, updateShop, deleteShop,
} from '@/api/admin'
import type { AdminShopItem } from '@/api/admin'
import { useAdminStore } from '@/stores/admin'

const adminStore = useAdminStore()

// ---- 数据 ----
const dashboard = ref<DashboardData | null>(null)
const shops = ref<AdminShopItem[]>([])
const refreshing = ref(false)
const seeding = ref(false)
const saving = ref(false)
const loading = ref(true)

// ---- 编辑状态 ----
const editingId = ref<number | null>(null)
const editForm = reactive({
  shop_id: 0,
  name: '',
  address: '',
  phone: '',
  open_time: '',
  close_time: '',
  description: '',
  facilities: '',
  tags: '',
  sort_order: 0,
})

// ---- 新增弹窗 ----
const showCreate = ref(false)
const createForm = reactive({
  name: '',
  address: '',
  phone: '',
  open_time: '09:00',
  close_time: '22:00',
  description: '',
})

onMounted(() => {
  if (!adminStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/admin-login/admin-login' })
    return
  }
  fetchData()
})

async function fetchData() {
  refreshing.value = true
  loading.value = true
  try {
    const [dashRes, shopRes] = await Promise.all([
      getDashboard(),
      getAdminShops(),
    ])
    if (dashRes.code === 200) dashboard.value = dashRes.data
    if (shopRes.code === 200) shops.value = shopRes.data || []
  } finally {
    refreshing.value = false
    loading.value = false
  }
}

// ---- 种子数据 ----
async function handleSeed() {
  seeding.value = true
  try {
    const res = await seedData()
    if (res.code === 200) {
      uni.showToast({ title: res.msg, icon: 'success' })
      fetchData()
    }
  } finally {
    seeding.value = false
  }
}

// ---- 编辑 ----
function startEdit(s: AdminShopItem) {
  editingId.value = s.id
  editForm.shop_id = s.id
  editForm.name = s.name
  editForm.address = s.address
  editForm.phone = s.phone
  editForm.open_time = s.open_time
  editForm.close_time = s.close_time
  editForm.description = s.description
  editForm.facilities = s.facilities.replace(/[\[\]"]/g, '').replace(/,/g, ', ')
  editForm.tags = s.tags.replace(/[\[\]"]/g, '').replace(/,/g, ', ')
  editForm.sort_order = s.sort_order
}

function cancelEdit() {
  editingId.value = null
}

async function handleSave() {
  if (!editForm.name.trim()) {
    uni.showToast({ title: '请输入门店名称', icon: 'none' })
    return
  }
  saving.value = true
  try {
    const payload: any = {
      shop_id: editForm.shop_id,
      name: editForm.name.trim(),
      address: editForm.address.trim(),
      phone: editForm.phone.trim(),
      open_time: editForm.open_time,
      close_time: editForm.close_time,
      description: editForm.description.trim(),
      sort_order: Number(editForm.sort_order) || 0,
    }
    // 将逗号分隔字符串转为 JSON 数组格式存后端
    if (editForm.facilities.trim()) {
      const arr = editForm.facilities.split(/[,，]/).map(s => s.trim()).filter(Boolean)
      payload.facilities = JSON.stringify(arr)
    }
    if (editForm.tags.trim()) {
      const arr = editForm.tags.split(/[,，]/).map(s => s.trim()).filter(Boolean)
      payload.tags = JSON.stringify(arr)
    }
    const res = await updateShop(payload)
    if (res.code === 200) {
      uni.showToast({ title: '保存成功', icon: 'success' })
      editingId.value = null
      fetchData()
    }
  } finally {
    saving.value = false
  }
}

// ---- 新增 ----
function openCreate() {
  createForm.name = ''
  createForm.address = ''
  createForm.phone = ''
  createForm.open_time = '09:00'
  createForm.close_time = '22:00'
  createForm.description = ''
  showCreate.value = true
}

async function handleCreate() {
  if (!createForm.name.trim()) {
    uni.showToast({ title: '请输入门店名称', icon: 'none' })
    return
  }
  saving.value = true
  try {
    const res = await createShop({
      name: createForm.name.trim(),
      address: createForm.address.trim(),
      phone: createForm.phone.trim(),
      open_time: createForm.open_time,
      close_time: createForm.close_time,
      description: createForm.description.trim(),
    })
    if (res.code === 200) {
      uni.showToast({ title: '创建成功', icon: 'success' })
      showCreate.value = false
      fetchData()
    }
  } finally {
    saving.value = false
  }
}

// ---- 删除 ----
function confirmDelete(s: AdminShopItem) {
  uni.showModal({
    title: `确认删除「${s.name}」?`,
    content: `该门店下有 ${s.site_count} 个场地，删除后不可恢复。`,
    confirmColor: '#FF5A33',
    success: async (ok) => {
      if (ok.confirm) {
        try {
          const res = await deleteShop(s.id)
          if (res.code === 200) {
            uni.showToast({ title: '已删除', icon: 'success' })
            fetchData()
          }
        } catch {}
      }
    },
  })
}

// ---- 退出 ----
function handleLogout() {
  uni.showModal({
    title: '确认退出',
    content: '确定要退出管理后台吗？',
    success: (res) => {
      if (res.confirm) {
        adminStore.logout()
        uni.reLaunch({ url: '/pages/admin-login/admin-login' })
      }
    },
  })
}
</script>

<style lang="scss" scoped>
.admin-dash {
  min-height: 100vh;
  background: $paper;
  background-image:
    linear-gradient($line 1px, transparent 1px),
    linear-gradient(90deg, $line 1px, transparent 1px);
  background-size: 46px 46px;
  padding: 32rpx;
  padding-bottom: 80rpx;
}

/* ---- 顶栏 ---- */
.header {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 0;
  margin-bottom: 32rpx;
  border-bottom: 2rpx solid $line;
}
.header-title {
  font-size: 34rpx; font-weight: 700; color: $ink; flex: 1;
}
.header-user {
  font-size: 26rpx; color: $court-soft; background: $paper-2;
  padding: 8rpx 20rpx; border-radius: $radius-sm;
}
.header-logout {
  font-size: 26rpx; color: $signal; padding: 8rpx 20rpx;
  border: 2rpx solid $signal; border-radius: $radius-sm;
  &:active { opacity: 0.7; }
}

/* ---- 统计卡 ---- */
.stats-row {
  display: grid; grid-template-columns: repeat(2, 1fr);
  gap: 20rpx; margin-bottom: 32rpx;
}
.stat-card {
  background: $paper-2; border-radius: $radius-lg;
  padding: 32rpx 28rpx; box-shadow: $shadow-card;
}
.stat-num {
  font-size: 44rpx; font-weight: 800; color: $ink; font-family: $font-mono;
}
.stat-label { font-size: 24rpx; color: $court-soft; margin-top: 8rpx; }
.stat-users .stat-num { color: $court; }
.stat-shops .stat-num { color: #2563eb; }
.stat-orders .stat-num { color: #9333ea; }
.stat-revenue .stat-num { color: $signal; }

/* ---- 操作按钮 ---- */
.actions {
  display: flex; gap: 20rpx; margin-bottom: 40rpx;
}
.action-btn {
  flex: 1; height: 80rpx; line-height: 80rpx;
  border-radius: $radius-md; font-size: 27rpx;
  font-weight: 600; border: none; text-align: center;
  &:active { opacity: 0.85; }
}
.btn-seed { background: $court; color: #fff; }
.btn-refresh { background: $paper-2; color: $ink; border: 2rpx solid $line-strong; }

/* ---- 区块 ---- */
.section { margin-bottom: 40rpx; }
.section-head {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 20rpx; flex-wrap: wrap; gap: 12rpx;
}
.section-title { font-size: 30rpx; font-weight: 700; color: $ink; }
.section-count { font-size: 24rpx; color: $court-soft; }

.btn-add {
  font-size: 24rpx; padding: 10rpx 28rpx; height: auto; line-height: 1.5;
  background: $court; color: #fff; border-radius: $radius-sm;
  border: none; font-weight: 600;

  &::after { display: none; }
  &:active { opacity: 0.85; }
}

.empty-state {
  background: $paper-2; border-radius: $radius-lg;
  padding: 60rpx; text-align: center;
  color: rgba($ink, 0.45); font-size: 28rpx;
}

/* ---- 门店列表 ---- */
.shop-list { max-height: 1200rpx; }
.shop-item {
  background: $paper-2; border-radius: $radius-lg;
  padding: 28rpx 32rpx; box-shadow: $shadow-card;
  margin-bottom: 16rpx;
}

/* --- 展示态 --- */
.shop-display { display: flex; justify-content: space-between; gap: 16rpx; }
.shop-main { flex: 1; min-width: 300rpx; }
.shop-name-row {
  display: flex; align-items: center; gap: 12rpx; margin-bottom: 6rpx;
}
.shop-name { font-size: 30rpx; font-weight: 700; color: $ink; }
.shop-active {
  font-size: 20rpx; padding: 2rpx 12rpx; border-radius: $radius-sm;
  background: rgba($ink, 0.08); color: rgba($ink, 0.45);
  &.active { background: $ok-bg; color: $ok-ink; }
}
.shop-addr { font-size: 25rpx; color: rgba($ink, 0.55); margin-bottom: 8rpx; }
.shop-meta-row {
  display: flex; gap: 20rpx; flex-wrap: wrap; margin-bottom: 8rpx;
}
.shop-time { font-size: 23rpx; color: $court-soft; }
.shop-desc {
  font-size: 24rpx; color: rgba($ink, 0.4);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  max-width: 500rpx; display: block;
}
.shop-actions {
  display: flex; flex-direction: column; gap: 12rpx;
  justify-content: center; flex-shrink: 0;
}
.btn-edit, .btn-del {
  width: 140rpx; height: 64rpx; line-height: 64rpx;
  font-size: 24rpx; border-radius: $radius-sm; border: none;
  padding: 0; margin: 0;

  &::after { display: none; }
}
.btn-edit { background: $paper; border: 2rpx solid $line-strong; }
.btn-edit:active { opacity: 0.7; }
.btn-del { background: $crit-bg; color: $crit-ink; border: none; }
.btn-del:active { opacity: 0.7; }

/* ---- 编辑态表单 ---- */
.shop-edit { }
.edit-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 16rpx 20rpx;
}
.form-item { display: flex; flex-direction: column; gap: 6rpx; }
.form-item.half { grid-column: span 1; }
.form-item.full { grid-column: span 2; }
.form-label { font-size: 23rpx; color: $court-soft; font-weight: 600; }
.form-input {
  height: 68rpx; padding: 0 18rpx; font-size: 26rpx;
  background: $paper; border: 2rpx solid $line-strong;
  border-radius: $radius-sm; color: $ink;
  box-sizing: border-box;

  &:focus { border-color: $court; }
}
.form-textarea {
  min-height: 100rpx; padding: 14rpx 18rpx; font-size: 26rpx;
  background: $paper; border: 2rpx solid $line-strong;
  border-radius: $radius-sm; color: $ink;
  box-sizing: border-box;
}
.edit-btns {
  display: flex; gap: 16rpx; margin-top: 24rpx;
  justify-content: flex-end;
}
.btn-save, .btn-cancel {
  width: 180rpx; height: 72rpx; line-height: 72rpx;
  font-size: 27rpx; border-radius: $radius-md; border: none;
  padding: 0; margin: 0;

  &::after { display: none; }
}
.btn-save { background: $court; color: #fff; font-weight: 600; }
.btn-save:active { opacity: 0.85; }
.btn-cancel { background: $paper; color: $ink; border: 2rpx solid $line-strong; }
.btn-cancel:active { opacity: 0.7; }

/* ---- 弹窗 ---- */
.modal-mask {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0;
  background: rgba($ink, 0.45); z-index: 999;
  display: flex; align-items: center; justify-content: center;
  padding: 48rpx;
}
.modal-content {
  width: 100%; max-width: 680rpx;
  background: $paper-2; border-radius: $radius-xl;
  box-shadow: $shadow-pop; padding: 36rpx;
}
.modal-title {
  font-size: 32rpx; font-weight: 700; color: $ink;
  margin-bottom: 24rpx; text-align: center;
}
.modal-body { max-height: 70vh; overflow-y: auto; }

/* ---- 底部 ---- */
.footer {
  text-align: center; padding: 40rpx 0 20rpx;
  font-size: 22rpx; color: rgba($ink, 0.25);
}
</style>
