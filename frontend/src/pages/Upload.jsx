import { useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { useUploadMutation, useUploadsQuery } from '../hooks/useUploads.js'
import DatasetCard from '../components/genome/DatasetCard.jsx'

export default function Upload() {
  const [dragActive, setDragActive] = useState(false)
  const [latestResults, setLatestResults] = useState([]) // richest data: includes preview
  const fileInputRef = useRef(null)

  const uploadsQuery = useUploadsQuery()
  const uploadMutation = useUploadMutation()

  function handleFiles(fileList) {
    const files = Array.from(fileList || [])
    if (files.length === 0) return
    uploadMutation.mutate(files, {
      onSuccess: (data) => setLatestResults(data.uploads),
    })
  }

  function onDrop(event) {
    event.preventDefault()
    setDragActive(false)
    handleFiles(event.dataTransfer.files)
  }

  // Merge the session's persisted uploads with the richer just-uploaded
  // results (which carry preview/columns) so a dataset never regresses to a
  // plainer card after the query refetches.
  const mergedUploads = useMemo(() => {
    const byId = new Map()
    for (const u of uploadsQuery.data?.uploads || []) {
      byId.set(u.id, u)
    }
    for (const u of latestResults) {
      if (u.id !== -1) byId.set(u.id, { ...byId.get(u.id), ...u })
      else byId.set(`failed-${u.filename}-${Math.random()}`, u) // failed uploads have no id
    }
    return Array.from(byId.values()).sort(
      (a, b) => new Date(b.uploaded_at) - new Date(a.uploaded_at),
    )
  }, [uploadsQuery.data, latestResults])

  const readyCount = mergedUploads.filter((u) => u.status === 'ready').length

  return (
    <div className="max-w-3xl">
      <h1 className="text-2xl font-semibold text-navy">Business Genome</h1>
      <p className="mt-2 text-slate-600">
        Upload sales, customer, support, inventory, and marketing CSVs. BusinessDNA sequences
        each one — detecting its type and validating its structure — into your Business
        Genome.
      </p>

      <div
        onDragOver={(e) => {
          e.preventDefault()
          setDragActive(true)
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={onDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`mt-6 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-10 text-center transition-colors ${
          dragActive ? 'border-indigo-brand bg-indigo-50' : 'border-slate-300 bg-white'
        }`}
      >
        <p className="font-medium text-navy">Drop CSVs here, or click to choose files</p>
        <p className="mt-1 text-sm text-slate-500">sales.csv, customers.csv, support.csv, inventory.csv, marketing.csv</p>
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv"
          multiple
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
      </div>

      {uploadMutation.isPending && (
        <p className="mt-4 text-sm text-indigo-brand">Sequencing your Business Genome…</p>
      )}
      {uploadMutation.isError && (
        <p className="mt-4 text-sm text-critical">
          Upload failed: {uploadMutation.error?.message || 'unknown error'}
        </p>
      )}

      {mergedUploads.length > 0 && (
        <div className="mt-8 rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-sm font-medium text-navy">
            {readyCount > 0
              ? `Genome sequenced — ${readyCount} dataset${readyCount === 1 ? '' : 's'} ready`
              : 'No datasets ready yet'}
          </p>
          {readyCount > 0 && (
            <Link
              to="/pulse"
              state={{ fromGenome: true }}
              className="mt-2 inline-block text-sm font-medium text-indigo-brand hover:underline"
            >
              View Business Pulse →
            </Link>
          )}
        </div>
      )}

      <div className="mt-4 space-y-3">
        {mergedUploads.length === 0 && !uploadMutation.isPending && (
          <p className="text-sm text-slate-400">
            No datasets yet — drop your CSVs above to build your Business Genome.
          </p>
        )}
        {mergedUploads.map((upload) => (
          <DatasetCard key={upload.id ?? upload.filename} upload={upload} />
        ))}
      </div>
    </div>
  )
}
