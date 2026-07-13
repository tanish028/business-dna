import { Routes, Route } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout.jsx'
import Home from './pages/Home.jsx'
import Upload from './pages/Upload.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Diagnosis from './pages/Diagnosis.jsx'
import Simulation from './pages/Simulation.jsx'
import ExecutiveReport from './pages/ExecutiveReport.jsx'

// Route slugs use BusinessDNA's branded vocabulary (see
// docs/IMPLEMENTATION_PLAN.md, section 5 "Branding pass"). Components and
// API paths underneath are unchanged.
function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Home />} />
        <Route path="/genome" element={<Upload />} />
        <Route path="/pulse" element={<Dashboard />} />
        <Route path="/diagnosis" element={<Diagnosis />} />
        <Route path="/strategy-lab" element={<Simulation />} />
        <Route path="/report" element={<ExecutiveReport />} />
      </Route>
    </Routes>
  )
}

export default App
