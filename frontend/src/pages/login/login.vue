<template>
  <view class="page-login">
    <view class="login-card">
      <!-- Logo / 标题 -->
      <view class="login-header">
        <text class="login-logo">🏸</text>
        <text class="login-name">星羽暗夜</text>
        <text class="login-sub">Dark Night</text>
      </view>

      <!-- 手机号登录 -->
      <view class="login-form">
        <view class="input-row">
          <text class="input-prefix">+86</text>
          <input
            v-model="phone"
            class="input"
            type="number"
            maxlength="11"
            placeholder="请输入手机号"
          />
        </view>
        <view class="input-row">
          <input
            v-model="code"
            class="input"
            type="number"
            maxlength="6"
            placeholder="验证码"
          />
          <view class="code-btn" :class="{ disabled: countdown > 0 }" @click="sendCode">
            <text>{{ countdown > 0 ? `${countdown}s` : '获取验证码' }}</text>
          </view>
        </view>
        <view class="login-btn" @click="onLogin">
          <text>登录</text>
        </view>
      </view>

      <!-- 微信登录 -->
      <view class="wx-login-btn" @click="onWxLogin" v-if="isMp">
        <text>微信一键登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from '@dcloudio/uni-app'
import { sendPhoneCode, phoneCodeLogin, wxLogin as apiWxLogin } from '@/api/endpoints'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const phone = ref('')
const code = ref('')
const countdown = ref(0)

// #ifdef MP-WEIXIN
const isMp = true
// #else
const isMp = false
// #endif

function sendCode() {
  if (countdown.value > 0) return
  if (!/^1[3-9]\d{9}$/.test(phone.value)) {
    uni.showToast({ title: '请输入正确手机号', icon: 'none' })
    return
  }
  sendPhoneCode(phone.value).then(res => {
    if (res.code === 200) {
      uni.showToast({ title: '验证码已发送' })
      countdown.value = 60
      const timer = setInterval(() => {
        countdown.value--
        if (countdown.value <= 0) clearInterval(timer)
      }, 1000)
    } else {
      uni.showToast({ title: res.msg, icon: 'none' })
    }
  })
}

async function onLogin() {
  if (!phone.value || !code.value) {
    uni.showToast({ title: '请填写完整', icon: 'none' })
    return
  }
  const res = await phoneCodeLogin(phone.value, code.value)
  if (res.code === 200 && res.data) {
    userStore.setLoginData(res.data.token, res.data.user)
    uni.showToast({ title: '登录成功' })
    setTimeout(() => uni.switchTab({ url: '/pages/index/index' }), 500)
  } else {
    uni.showToast({ title: res.msg || '登录失败', icon: 'none' })
  }
}

async function onWxLogin() {
  // #ifdef MP-WEIXIN
  uni.login({
    provider: 'weixin',
    success: async (loginRes: any) => {
      const res = await apiWxLogin(loginRes.code)
      if (res.code === 200 && res.data) {
        userStore.setLoginData(res.data.token, res.data.user)
        uni.showToast({ title: '登录成功' })
        setTimeout(() => uni.switchTab({ url: '/pages/index/index' }), 500)
      }
    },
    fail: () => {
      uni.showToast({ title: '微信登录失败', icon: 'none' })
    },
  })
  // #endif
}
</script>

<style lang="scss" scoped>
.page-login {
  min-height: 100vh;
  background: $paper;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30px;
}
.login-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-xl;
  padding: 40px 24px 30px;
  width: 100%;
  max-width: 360px;
}
.login-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 30px;
}
.login-logo { font-size: 48px; }
.login-name {
  font-family: $font-disp;
  font-size: 24px;
  font-weight: 800;
  color: $ink;
  margin-top: 10px;
}
.login-sub {
  font-size: 13px;
  color: $court-soft;
  margin-top: 4px;
}
.login-form { display: flex; flex-direction: column; gap: 14px; }
.input-row {
  display: flex;
  align-items: center;
  background: $paper;
  border: 1px solid $line;
  border-radius: $radius-md;
  overflow: hidden;
}
.input-prefix {
  padding: 0 12px;
  font-size: 15px;
  color: $court-soft;
  border-right: 1px solid $line;
}
.input {
  flex: 1;
  padding: 12px 14px;
  font-size: 15px;
}
.code-btn {
  padding: 12px 14px;
  font-size: 13px;
  color: $court;
  white-space: nowrap;
  border-left: 1px solid $line;
  cursor: pointer;
  &.disabled { color: $court-soft; }
}
.login-btn {
  background: $court;
  padding: 14px;
  border-radius: $radius-md;
  text-align: center;
  cursor: pointer;
  text {
    color: #fff;
    font-size: 17px;
    font-weight: 600;
  }
}
.wx-login-btn {
  margin-top: 18px;
  padding: 12px;
  border-radius: $radius-md;
  border: 1px solid $court;
  text-align: center;
  cursor: pointer;
  text {
    color: $court;
    font-size: 15px;
    font-weight: 500;
  }
}
</style>
