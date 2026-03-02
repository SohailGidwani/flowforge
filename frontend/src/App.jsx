import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom'
import Home from './pages/Home'
import Race from './pages/Race'
import Leaderboard from './pages/Leaderboard'
import Research from './pages/Research'

function NavLink({ to, children }) {
  const location = useLocation()
  const active = location.pathname === to
  return (
    <Link
      to={to}
      className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
        active
          ? 'bg-forge-600/20 text-forge-400'
          : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800'
      }`}
    >
      {children}
    </Link>
  )
}

function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col">
      <nav className="border-b border-gray-800 bg-gray-950/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Link to="/" className="flex items-center gap-2.5">
              <div className="w-8 h-8 bg-gradient-to-br from-forge-500 to-forge-700 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-sm">FF</span>
              </div>
              <span className="text-lg font-bold text-white">FlowForge</span>
            </Link>
            <div className="flex items-center gap-1">
              <NavLink to="/">Arena</NavLink>
              <NavLink to="/leaderboard">Leaderboard</NavLink>
              <NavLink to="/research">Research</NavLink>
            </div>
          </div>
        </div>
      </nav>
      <main className="flex-1">{children}</main>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/race/:taskId" element={<Race />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
          <Route path="/research" element={<Research />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
