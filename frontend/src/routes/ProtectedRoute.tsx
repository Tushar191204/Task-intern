import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function ProtectedRoute() {
  const { user, loading } = useAuth()
  if (loading) return <div className="loading-screen">Loading SmartTask...</div>
  return user ? <Outlet /> : <Navigate to="/signin" replace />
}
