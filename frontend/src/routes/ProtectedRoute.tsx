import { Navigate, Outlet } from 'react-router-dom'

function ProtectedRoute() {
  const accessToken = sessionStorage.getItem('access_token')

  if (!accessToken) {
    return <Navigate to="/login" replace />
  }

  return <Outlet />
}

export default ProtectedRoute