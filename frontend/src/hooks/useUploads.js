import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getUploadPreview, listUploads, uploadDatasets } from '../services/uploads.js'
import { getSessionId, setSessionId } from '../utils/session.js'

export function useUploadsQuery() {
  return useQuery({
    queryKey: ['uploads', getSessionId()],
    queryFn: listUploads,
    enabled: Boolean(getSessionId()),
  })
}

export function useUploadMutation() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: uploadDatasets,
    onSuccess: (data) => {
      if (data.session_id) setSessionId(data.session_id)
      queryClient.invalidateQueries({ queryKey: ['uploads'] })
    },
  })
}

export function usePreviewQuery(uploadId, enabled) {
  return useQuery({
    queryKey: ['upload-preview', uploadId],
    queryFn: () => getUploadPreview(uploadId),
    enabled: Boolean(uploadId) && enabled,
  })
}
