import { useState } from 'react'
import { usePreviewQuery } from '../../hooks/useUploads.js'
import { datasetTypeLabel, STATUS_STYLES } from '../../utils/datasetTypes.js'

// Renders one sequenced dataset. If the upload response already included
// columns/preview (a file just uploaded this session) we show them
// directly; otherwise (a dataset restored from a page reload via
// GET /api/uploads) we lazily fetch the preview only when expanded.
export default function DatasetCard({ upload }) {
  const [expanded, setExpanded] = useState(false)
  const hasInlinePreview = Array.isArray(upload.preview) && upload.preview.length > 0
  const needsFetch = expanded && !hasInlinePreview && upload.status === 'ready'
  const { data: fetchedPreview, isLoading: previewLoading } = usePreviewQuery(upload.id, needsFetch)

  const columns = hasInlinePreview ? upload.columns : fetchedPreview?.columns
  const rows = hasInlinePreview ? upload.preview : fetchedPreview?.preview

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="font-medium text-navy">{upload.filename}</p>
          <p className="mt-1 text-xs text-slate-500">
            {upload.row_count != null ? `${upload.row_count} rows` : '—'}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-brand">
            {datasetTypeLabel(upload.dataset_type)}
          </span>
          <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${STATUS_STYLES[upload.status] || STATUS_STYLES.pending}`}>
            {upload.status}
          </span>
        </div>
      </div>

      {upload.error && (
        <p className="mt-2 text-sm text-critical">{upload.error}</p>
      )}

      {upload.status === 'ready' && (
        <button
          type="button"
          onClick={() => setExpanded((v) => !v)}
          className="mt-3 text-sm font-medium text-indigo-brand hover:underline"
        >
          {expanded ? 'Hide preview' : 'Show preview'}
        </button>
      )}

      {expanded && (
        <div className="mt-3 overflow-x-auto rounded-lg border border-slate-100">
          {previewLoading && <p className="p-3 text-sm text-slate-400">Loading preview…</p>}
          {columns && rows && (
            <table className="min-w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500">
                <tr>
                  {columns.map((col) => (
                    <th key={col} className="whitespace-nowrap px-3 py-2 font-medium">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((row, i) => (
                  <tr key={i} className="border-t border-slate-100">
                    {columns.map((col) => (
                      <td key={col} className="whitespace-nowrap px-3 py-2 text-slate-700">
                        {String(row[col] ?? '')}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  )
}
