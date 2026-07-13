import { useQuery } from '@tanstack/react-query'
import { getDashboard } from '../services/dashboard.js'
import { getSessionId } from '../utils/session.js'

export function useDashboardQuery(options = {}) {
  return useQuery({
    queryKey: ['dashboard', getSessionId()],
    queryFn: getDashboard,
    enabled: Boolean(getSessionId()),
    ...options,
  })
}
