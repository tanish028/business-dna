import api from './api.js'

export async function getDashboard() {
  const { data } = await api.get('/api/dashboard')
  return data // { status: 'empty' | 'ready', overall, categories, message }
}
