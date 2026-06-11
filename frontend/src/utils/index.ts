/**
 * 工具函数
 */

/** 分 → 元，保留两位 */
export function centsToYuan(cents: number): string {
  return (cents / 100).toFixed(2)
}

/** 分 → 元，数字 */
export function centsToYuanNum(cents: number): number {
  return Math.round(cents / 100 * 100) / 100
}

/** 格式化日期 YYYY-MM-DD */
export function formatDate(date: Date): string {
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

/** 获取最近7天日期 */
export function getWeekDates(today = new Date()): string[] {
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(today)
    d.setDate(d.getDate() + i)
    return formatDate(d)
  })
}

/** 星期几 */
const WEEKDAYS = ['日', '一', '二', '三', '四', '五', '六']
export function getWeekday(dateStr: string): string {
  const d = new Date(dateStr)
  return `周${WEEKDAYS[d.getDay()]}`
}

/** 生成幂等键 */
export function generateIdempotentKey(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
}

/** 订单状态映射 */
export const ORDER_STATUS_MAP: Record<string, { label: string; color: string }> = {
  pending:   { label: '待支付', color: '#FF5A33' },
  paid:      { label: '已支付', color: '#1B6E54' },
  cancelled: { label: '已取消', color: '#999' },
  refunded:  { label: '已退款', color: '#999' },
  completed: { label: '已完成', color: '#1B6E54' },
}

/** 获取订单状态标签 */
export function getOrderStatusLabel(status: string): string {
  return ORDER_STATUS_MAP[status]?.label || status
}

/** 获取订单状态颜色 */
export function getOrderStatusColor(status: string): string {
  return ORDER_STATUS_MAP[status]?.color || '#999'
}
