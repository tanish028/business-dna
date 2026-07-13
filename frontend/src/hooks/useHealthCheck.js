import { useQuery } from '@tanstack/react-query'
import api from '../services/api.js'

// Phase 1 sanity hook: confirms the frontend can reach the backend.
// Later phases replace/extend this with real dashboard/diagnosis hooks.
export function useHealthCheck() {
  return useQuery({
    queryKey: ['health'],
    queryFn: async () => {
      const { data } = await api.get('/health')
      return data
    },
  })
}
