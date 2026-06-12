/**
 * 网络请求拦截器
 * - JWT token 自动注入
 * - loading 计数防重叠
 * - 统一错误处理
 * - 401 自动跳登录
 */
import { useUserStore } from '@/stores/user'

const BASE_URL = ''

let loadingCount = 0

function showLoading() {
  if (loadingCount === 0) {
    uni.showLoading({ title: '加载中...', mask: true })
  }
  loadingCount++
}

function hideLoading() {
  loadingCount--
  if (loadingCount <= 0) {
    loadingCount = 0
    uni.hideLoading()
  }
}

interface RequestOptions {
  url: string
  method?: 'GET' | 'POST'
  data?: Record<string, any>
  header?: Record<string, string>
  showLoad?: boolean
  formData?: boolean // 表单提交（form-urlencoded）
}

export interface ApiResponse<T = any> {
  code: number
  msg: string
  data: T
}

export function request<T = any>(options: RequestOptions): Promise<ApiResponse<T>> {
  const { url, method = 'POST', data = {}, showLoad = true, formData = false, header: customHeader } = options

  if (showLoad) showLoading()

  const userStore = useUserStore()
  const header: Record<string, string> = {}

  // 先合并调用方传入的自定义 header（优先级最高）
  if (customHeader) {
    Object.assign(header, customHeader)
  }

  // JWT token 注入（仅当调用方未手动传 Authorization 时）
  if (!header['Authorization'] && userStore.token) {
    header['Authorization'] = `Bearer ${userStore.token}`
  }

  // form-urlencoded
  if (formData) {
    header['content-type'] = 'application/x-www-form-urlencoded'
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method,
      data,
      header,
      success: (res) => {
        const body = res.data as ApiResponse<T>
        if (body.code === 401) {
          userStore.logout()
          uni.reLaunch({ url: '/pages/login/login' })
          reject(new Error('请重新登录'))
          return
        }
        if (body.code !== 200) {
          uni.showToast({ title: body.msg || '请求失败', icon: 'none' })
        }
        resolve(body)
      },
      fail: (err) => {
        uni.showToast({ title: '网络异常', icon: 'none' })
        reject(err)
      },
      complete: () => {
        if (showLoad) hideLoading()
      },
    })
  })
}
