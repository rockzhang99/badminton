/**
 * 22 个 API 端点封装
 * 所有金额单位为分，前端展示 /100
 */
import { request, ApiResponse } from './request'

// ============ 公共 / 登录 ============

export function sendPhoneCode(phone: string) {
  return request({ url: '/common/get-phone-code', data: { phone } })
}

export function phoneCodeLogin(phone: string, code: string) {
  return request<{ token: string; user: any }>({
    url: '/common/phone-code-login',
    data: { phone, code },
  })
}

export function getTimeEnum() {
  return request<{ time_enum: any[] }>({ url: '/common/get/enum' })
}

export function uploadAvatar(filePath: string) {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: '/common/upload/avatar',
      filePath,
      name: 'file',
      success: (res) => resolve(JSON.parse(res.data)),
      fail: reject,
    })
  })
}

// ============ 微信 / 登录 ============

export function wxLogin(code: string) {
  return request<{ token: string; user: any }>({ url: '/wx/login', data: { code } })
}

export function getWxId() {
  return request({ url: '/wx/get/wx/id' })
}

// ============ 用户 ============

export function getUserInfo() {
  return request<any>({ url: '/wx/get/user/info' })
}

export function updateUserInfo(data: Record<string, any>) {
  return request({ url: '/wx/update/user/info', data })
}

// ============ 协议 ============

export function getAgreementAbout() {
  return request<{ agreement: any; about: any }>({ url: '/wx/get/agreement/about' })
}

// ============ 门店（多门店） ============

export function getShops() {
  return request<any[]>({ url: '/wx/get/shops' })
}

export function getShopDetail(shop_id: number) {
  return request<any>({ url: '/wx/get/shop/detail', data: { shop_id } })
}

export function getShopSurplusCount(shop_id: number) {
  return request<any[]>({ url: '/wx/get/shop/surplus/count', data: { shop_id } })
}

// ============ 排期 ============

export function recentlyReserve(shop_id: number) {
  return request<any[]>({ url: '/wx/recently/reserve', data: { shop_id } })
}

export function getSiteReserve(shop_id: number, date: string) {
  return request<any>({ url: '/wx/get/site/reserve', data: { shop_id, date } })
}

// ============ 订单 ============

export function addOrder(data: {
  shop_id: number
  date: string
  slots: { site_id: number; slot_id: number; date: string }[]
  idempotent_key?: string
}) {
  return request<{ order_no: string; order_id: number; total_amount: number }>({
    url: '/wx/add/order',
    data,
  })
}

export function getOrderList(status?: string, page = 1) {
  return request<{ list: any[]; total: number }>({
    url: '/wx/get/order/list',
    data: { status, page },
  })
}

export function getOrderDetail(order_id: number) {
  return request<any>({ url: '/wx/get/order/detail', data: { order_id } })
}

export function getOrderStatus(order_id: number) {
  return request<{ order_no: string; status: string }>({
    url: '/wx/get/order/status',
    data: { order_id },
  })
}

export function cancelOrder(order_id: number) {
  return request<any>({ url: '/wx/cancel/order', data: { order_id } })
}

// ============ 支付 ============

export function wxPay(order_id: number) {
  return request<any>({ url: '/wx/pay', data: { order_id } })
}

export function balancePay(order_id: number) {
  return request<any>({ url: '/wx/balance/pay', data: { order_id } })
}

// ============ 预约 ============

export function getMyReserveList() {
  return request<any[]>({ url: '/wx/get/my/reserve/list' })
}

export function getReserveDetail(reserve_id: number) {
  return request<any>({ url: '/wx/get/reserve/detail', data: { reserve_id } })
}

// ============ 反馈 ============

export function addFeedback(content: string, images = '', contact = '') {
  return request({ url: '/wx/add/feedback', data: { content, images, contact } })
}
