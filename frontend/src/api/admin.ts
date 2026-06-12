/**
 * 管理后台 API 封装
 */
import { request, ApiResponse } from './request'
import { useAdminStore } from '@/stores/admin'

/** 管理端请求（自动注入 admin token） */
export function adminRequest<T = any>(options: {
  url: string
  method?: 'GET' | 'POST'
  data?: Record<string, any>
  showLoad?: boolean
}): Promise<ApiResponse<T>> {
  const adminStore = useAdminStore()
  return request({
    ...options,
    header: {
      Authorization: `Bearer ${adminStore.token}`,
    },
  })
}

// ==================== 登录 ====================

export interface AdminLoginRes {
  token: string
  token_type: string
}

export function adminLogin(username: string, password: string) {
  // 登录接口不需要 admin token，用普通 request
  return request<AdminLoginRes>({
    url: '/admin/login',
    data: { username, password },
  })
}

// ==================== 仪表盘 ====================

export interface DashboardData {
  users: number
  shops: number
  orders: number
  revenue: number // 分
}

export function getDashboard() {
  return adminRequest<DashboardData>({ url: '/admin/dashboard' })
}

// ==================== 门店 CRUD ====================

export interface AdminShopItem {
  id: number
  name: string
  address: string
  phone: string
  open_time: string
  close_time: string
  description: string
  facilities: string
  tags: string
  longitude: number
  latitude: number
  is_active: boolean
  sort_order: number
  site_count: number
}

export interface ShopFormData {
  name: string
  address?: string
  phone?: string
  open_time?: string
  close_time?: string
  description?: string
  facilities?: string
  tags?: string
  longitude?: number
  latitude?: number
  sort_order?: number
}

export function getAdminShops() {
  return adminRequest<AdminShopItem[]>({ url: '/admin/shops' })
}

export function createShop(data: ShopFormData) {
  return adminRequest<{ id: number }>({ url: '/admin/shop/create', data })
}

export function updateShop(data: { shop_id: number; [key: string]: any }) {
  return adminRequest({ url: '/admin/shop/update', data })
}

export function deleteShop(shop_id: number) {
  return adminRequest({ url: '/admin/shop/delete', data: { shop_id } })
}

// ==================== 种子数据 ====================

export interface SeedDataRes {
  shops: number
  slots: number
  sites_total: number
}

export function seedData() {
  return adminRequest<SeedDataRes>({ url: '/admin/seed' })
}
