export function formatScore(score: number | null | undefined): string {
  if (score === null || score === undefined) return '—'
  return score.toFixed(1)
}

export function formatPercent(value: number): string {
  return `${(value * 100).toFixed(0)}%`
}

export function formatDate(dateStr: string): string {
  if (!dateStr) return '—'
  return dateStr.slice(0, 10)
}

export function getScoreColor(score: number | null | undefined): string {
  if (score === null || score === undefined) return '#64748B'
  if (score >= 80) return '#10B981'
  if (score >= 60) return '#34D399'
  if (score >= 40) return '#F59E0B'
  if (score >= 20) return '#F97316'
  return '#EF4444'
}

export function getStatusLabel(status: string): string {
  const map: Record<string, string> = {
    collected: '已采集',
    confirmed: '已确认',
    outdated: '待更新',
    unavailable: '不可获取',
    pending: '待填',
  }
  return map[status] || status
}

export function getStatusType(status: string): 'success' | 'warning' | 'error' | 'default' {
  const map: Record<string, 'success' | 'warning' | 'error' | 'default'> = {
    collected: 'success',
    confirmed: 'success',
    outdated: 'warning',
    unavailable: 'error',
    pending: 'default',
  }
  return map[status] || 'default'
}
