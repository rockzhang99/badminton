<template>
  <view class="admin-login">
    <view class="login-card">
      <view class="logo-area">
        <text class="logo-icon">⚙️</text>
        <text class="logo-title">管理后台</text>
        <text class="logo-sub">星羽暗夜 · Dark Night</text>
      </view>

      <view class="form-group">
        <view class="input-wrap">
          <text class="input-icon">👤</text>
          <input
            class="input"
            type="text"
            v-model="form.username"
            placeholder="管理员用户名"
            placeholder-class="placeholder"
            :disabled="loading"
          />
        </view>
      </view>

      <view class="form-group">
        <view class="input-wrap">
          <text class="input-icon">🔒</text>
          <input
            class="input"
            :type="showPwd ? 'text' : 'password'"
            v-model="form.password"
            placeholder="密码"
            placeholder-class="placeholder"
            :disabled="loading"
          />
          <text class="toggle-pwd" @click="showPwd = !showPwd">
            {{ showPwd ? '🙈' : '👁️' }}
          </text>
        </view>
      </view>

      <button class="btn-login" :loading="loading" @click="handleLogin">
        {{ loading ? '登录中...' : '登 录' }}
      </button>

      <view v-if="errorMsg" class="error-msg">{{ errorMsg }}</view>

      <view class="footer-tip">
        <text>默认账号: admin / admin123</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { adminLogin } from '@/api/admin'
import { useAdminStore } from '@/stores/admin'

const adminStore = useAdminStore()
const form = reactive({ username: '', password: '' })
const loading = ref(false)
const showPwd = ref(false)
const errorMsg = ref('')

async function handleLogin() {
  if (!form.username || !form.password) {
    errorMsg.value = '请输入用户名和密码'
    return
  }
  errorMsg.value = ''
  loading.value = true
  try {
    const res = await adminLogin(form.username, form.password)
    if (res.code === 200 && res.data) {
      adminStore.setLoginData(res.data.token, form.username)
      uni.reLaunch({ url: '/pages/admin-dashboard/admin-dashboard' })
    }
  } catch (e: any) {
    errorMsg.value = e.message || '登录失败，请检查网络'
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.admin-login {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $paper;
  background-image:
    linear-gradient($line 1px, transparent 1px),
    linear-gradient(90deg, $line 1px, transparent 1px);
  background-size: 46px 46px;
  padding: 40rpx;
}

.login-card {
  width: 100%;
  max-width: 560rpx;
  background: $paper-2;
  border-radius: $radius-xl;
  box-shadow: $shadow-pop;
  padding: 60rpx 48rpx;
}

.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 56rpx;
}

.logo-icon {
  font-size: 64rpx;
  margin-bottom: 16rpx;
}

.logo-title {
  font-size: 36rpx;
  font-weight: 700;
  color: $ink;
  letter-spacing: 2rpx;
}

.logo-sub {
  font-size: 24rpx;
  color: $court-soft;
  margin-top: 8rpx;
}

.form-group {
  margin-bottom: 28rpx;
}

.input-wrap {
  display: flex;
  align-items: center;
  background: $paper;
  border: 2rpx solid $line-strong;
  border-radius: $radius-md;
  padding: 0 24rpx;
  height: 88rpx;

  &:focus-within {
    border-color: $court;
  }
}

.input-icon {
  font-size: 28rpx;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.input {
  flex: 1;
  height: 100%;
  font-size: 28rpx;
  color: $ink;
}

.placeholder {
  color: rgba($ink, 0.35);
}

.toggle-pwd {
  font-size: 28rpx;
  padding: 8rpx;
  margin-left: 8rpx;
  flex-shrink: 0;
}

.btn-login {
  width: 100%;
  height: 88rpx;
  background: $court;
  color: #fff;
  font-size: 32rpx;
  font-weight: 600;
  border-radius: $radius-md;
  border: none;
  margin-top: 16rpx;
  letter-spacing: 4rpx;

  &[loading] {
    opacity: 0.7;
  }

  &:active {
    opacity: 0.85;
  }
}

.error-msg {
  margin-top: 24rpx;
  padding: 16rpx 24rpx;
  background: $crit-bg;
  color: $crit-ink;
  font-size: 26rpx;
  border-radius: $radius-sm;
  text-align: center;
}

.footer-tip {
  margin-top: 40rpx;
  text-align: center;
  font-size: 24rpx;
  color: rgba($ink, 0.4);
}
</style>
