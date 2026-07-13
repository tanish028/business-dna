import axios from 'axios'
import { getSessionId } from '../utils/session.js'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL })

// Attach the current analysis session_id (if any) to every request so the
// backend can scope uploads/dashboard/diagnosis/simulation/report to the
// right dataset without requiring login.
api.interceptors.request.use((config) => {
  const sessionId = getSessionId()
  if (sessionId) {
    config.headers['X-Session-Id'] = sessionId
  }
  return config
})

export default api
