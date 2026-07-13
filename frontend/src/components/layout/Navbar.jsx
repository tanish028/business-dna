import { Link } from 'react-router-dom'

export default function Navbar() {
  return (
    <header className="h-16 border-b border-slate-200 bg-white flex items-center px-6 justify-between">
      <Link to="/" className="font-semibold text-lg text-indigo-brand tracking-tight">
        BusinessDNA
      </Link>
      <span className="text-xs text-slate-400">Every business has a DNA. We help you read it.</span>
    </header>
  )
}
