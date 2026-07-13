export const DATASET_TYPE_LABELS = {
  sales: 'Sales',
  customers: 'Customers',
  support: 'Support',
  inventory: 'Inventory',
  marketing: 'Marketing',
  general: 'General',
}

export function datasetTypeLabel(type) {
  return DATASET_TYPE_LABELS[type] || 'General'
}

export const STATUS_STYLES = {
  ready: 'bg-emerald-50 text-emerald-brand',
  error: 'bg-red-50 text-critical',
  processing: 'bg-slate-100 text-slate-500',
  pending: 'bg-slate-100 text-slate-500',
}
