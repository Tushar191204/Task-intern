import { useEffect, useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { CheckSquare, LayoutDashboard, ListTodo, LogOut, Moon, Plus, Settings, Sun, UserRound } from 'lucide-react'
import { useAuth } from '../hooks/useAuth'
import TaskModal from '../components/TaskModal'

export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [createOpen, setCreateOpen] = useState(false)
  const [dark, setDark] = useState(() => localStorage.getItem('smarttask-theme') === 'dark')

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('smarttask-theme', dark ? 'dark' : 'light')
  }, [dark])

  const handleLogout = async () => {
    await logout()
    navigate('/signin')
  }

  const nav = [
    { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/tasks', label: 'My Tasks', icon: ListTodo },
    { to: '/profile', label: 'My Profile', icon: UserRound },
    { to: '/settings', label: 'Settings', icon: Settings },
  ]

  return <div className="app-shell">
    <aside className="sidebar">
      <NavLink to="/dashboard" className="brand"><span><CheckSquare size={20} /></span> SmartTask</NavLink>
      <button className="primary-button sidebar-create" onClick={() => setCreateOpen(true)}><Plus size={18} /> Create Task</button>
      <nav>
        {nav.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}><Icon size={18} /> {label}</NavLink>)}
      </nav>
      <div className="sidebar-footer">
        <button className="icon-button" onClick={() => setDark(value => !value)} title="Toggle theme">{dark ? <Sun size={18} /> : <Moon size={18} />}</button>
        <button className="nav-item logout" onClick={handleLogout}><LogOut size={18} /> Logout</button>
        <div className="user-chip"><div className="avatar">{user?.full_name?.charAt(0).toUpperCase()}</div><div><strong>{user?.full_name}</strong><span>{user?.email}</span></div></div>
      </div>
    </aside>
    <main className="main-content"><Outlet /></main>
    {createOpen && <TaskModal mode="create" onClose={() => setCreateOpen(false)} />}
  </div>
}
