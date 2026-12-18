import { useNavigate } from 'react-router-dom'
import { logoutUser } from '../api/auth'

function DashboardPage() {
  const navigate = useNavigate()

  const handleLogout = () => {
    logoutUser()
    navigate('/login')
  }

  return (
    <main className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between bg-white px-6 py-4 shadow-sm">
        <h1 className="text-xl font-bold text-blue-700">
          Pharmacy Management
        </h1>

        <button
          onClick={handleLogout}
          className="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700"
        >
          Logout
        </button>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-10">
        <h2 className="text-2xl font-bold text-slate-900">
          Dashboard
        </h2>

        <p className="mt-2 text-slate-600">
          Welcome to your Pharmacy Inventory Management Platform.
        </p>

        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[
            'Products',
            'Categories',
            'Suppliers',
            'Orders',
          ].map((item) => (
            <div
              key={item}
              className="rounded-xl bg-white p-6 shadow-sm"
            >
              <h3 className="text-lg font-semibold text-slate-800">
                {item}
              </h3>

              <p className="mt-2 text-sm text-slate-500">
                Manage {item.toLowerCase()}
              </p>
            </div>
          ))}
        </div>
      </section>
    </main>
  )
}

export default DashboardPage