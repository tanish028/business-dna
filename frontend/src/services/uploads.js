import api from './api.js'

export async function uploadDatasets(files) {
  const formData = new FormData()
  for (const file of files) {
    formData.append('files', file)
  }
  const { data } = await api.post('/api/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data // { session_id, uploads: [...] }
}

export async function listUploads() {
  const { data } = await api.get('/api/uploads')
  return data // { session_id, uploads: [...] }
}

export async function getUploadPreview(uploadId) {
  const { data } = await api.get(`/api/uploads/${uploadId}/preview`)
  return data // { id, filename, dataset_type, columns, preview, missing_values }
}
