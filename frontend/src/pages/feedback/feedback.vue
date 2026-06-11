<template>
  <view class="page-feedback">
    <view class="form-card">
      <text class="form-label">意见反馈</text>
      <textarea
        v-model="content"
        class="textarea"
        placeholder="请描述您遇到的问题或建议..."
        :maxlength="500"
      />
      <text class="count">{{ content.length }}/500</text>

      <text class="form-label contact-label">联系方式（选填）</text>
      <input v-model="contact" class="input" placeholder="手机号或微信号" />

      <view class="submit-btn" @click="onSubmit">
        <text>提交反馈</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { addFeedback } from '@/api/endpoints'

const content = ref('')
const contact = ref('')

async function onSubmit() {
  if (!content.value.trim()) {
    uni.showToast({ title: '请输入反馈内容', icon: 'none' })
    return
  }
  const res = await addFeedback(content.value, '', contact.value)
  if (res.code === 200) {
    uni.showToast({ title: '感谢反馈！' })
    setTimeout(() => uni.navigateBack(), 1000)
  }
}
</script>

<style lang="scss" scoped>
.page-feedback {
  min-height: 100vh;
  background: $paper;
  padding: 14px;
}
.form-card {
  background: $paper-2;
  border: 1px solid $line;
  border-radius: $radius-lg;
  padding: 18px;
}
.form-label {
  font-size: 15px;
  font-weight: 600;
  display: block;
  margin-bottom: 10px;
}
.textarea {
  width: 100%;
  height: 160px;
  background: $paper;
  border: 1px solid $line;
  border-radius: $radius-md;
  padding: 12px;
  font-size: 14px;
}
.count {
  text-align: right;
  font-size: 12px;
  color: #999;
  margin-bottom: 16px;
}
.contact-label {
  margin-top: 6px;
}
.input {
  width: 100%;
  background: $paper;
  border: 1px solid $line;
  border-radius: $radius-md;
  padding: 12px;
  font-size: 14px;
  margin-bottom: 18px;
}
.submit-btn {
  background: $court;
  padding: 14px;
  border-radius: $radius-md;
  text-align: center;
  cursor: pointer;
  text {
    color: #fff;
    font-size: 16px;
    font-weight: 600;
  }
}
</style>
