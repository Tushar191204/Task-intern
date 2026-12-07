import { useEffect, useEffectEvent, useState } from 'react'
import { AlertTriangle, CheckCircle2, Clock3, ClipboardList, ListChecks, Plus } from 'lucide-react'
import toast from 'react-hot-toast'
import { api, errorMessage } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import type { Task } from '../types'
import TaskModal from '../components/TaskModal'

export default function Dashboard() {
  const { user } = useAuth()
  const [tasks, setTasks] = useState<Task[]>([])
  const [stats, setStats] = useState({ total: 0, completed: 0, pending: 0, in_progress: 0, overdue: 0 })
  const [loading, setLoading] = useState(true)
  const [createOpen, setCreateOpen] = useState(false)

  const load = async () => {
    try {
      const [taskResponse, statsResponse] = await Promise.all([
        api.get<{ items: Task[] }>('/api/tasks?page_size=6&sort_by=created_at&sort_order=desc'),
        api.get<typeof stats>('/api/tasks/stats'),
      ])
      setTasks(taskResponse.data.items)
      setStats(statsResponse.data)
    } catch (error: unknown) {
      toast.error(errorMessage(error, 'Could not load dashboard data'))
    }
    finally { setLoading(false) }
  }
  const refreshTasks = useEffectEvent(() => { void load() })
  useEffect(() => {
    const timer = window.setTimeout(() => refreshTasks(), 0)
    const handler = () => refreshTasks()
    window.addEventListener('smarttask-refresh', handler)
    return () => { window.clearTimeout(timer); window.removeEventListener('smarttask-refresh', handler) }
  }, [])

  const cards = [
    { label: 'Total tasks', value: stats.total, icon: ListChecks, tone: 'violet' },
    { label: 'Completed', value: stats.completed, icon: CheckCircle2, tone: 'green' },
    { label: 'Pending', value: stats.pending, icon: ClipboardList, tone: 'amber' },
    { label: 'In progress', value: stats.in_progress, icon: Clock3, tone: 'amber' },
    { label: 'Overdue', value: stats.overdue, icon: AlertTriangle, tone: 'red' },
  ]

  return <div className="page"><div className="page-header"><div><p className="eyebrow">Overview</p><h1>Good morning, {user?.full_name?.split(' ')[0]}</h1><p>Here is where your work stands today.</p></div><button className="primary-button" onClick={() => setCreateOpen(true)}><Plus size={18} /> New task</button></div>
    {loading ? <div className="stat-grid">{[1,2,3,4,5].map(item => <div className="stat-card skeleton" key={item} />)}</div> : <div className="stat-grid">{cards.map(({ label, value, icon: Icon, tone }) => <div className="stat-card" key={label}><div className={`stat-icon ${tone}`}><Icon size={20} /></div><div><span>{label}</span><strong>{value}</strong></div></div>)}</div>}
    <section className="panel"><div className="panel-header"><div><p className="eyebrow">Recent activity</p><h2>Recent tasks</h2></div></div>{loading ? <div className="skeleton rows" /> : tasks.length ? <div className="task-list">{tasks.slice(0, 6).map(task => <div className="task-row" key={task.id}><span className={`priority-dot ${task.priority.toLowerCase()}`} /><div className="task-main"><strong>{task.title}</strong><span>{task.description || 'No description'}</span></div><b className={`status ${task.status.toLowerCase().replace(' ', '-')}`}>{task.status}</b><span className="storage-tag">{task.storage_type}</span></div>)}</div> : <div className="empty-state"><CheckCircle2 size={28} /><h3>No tasks yet</h3><p>Create your first task to start building momentum.</p><button className="primary-button" onClick={() => setCreateOpen(true)}><Plus size={17} /> Create task</button></div>}</section>
    {createOpen && <TaskModal mode="create" onClose={() => setCreateOpen(false)} onSaved={() => window.dispatchEvent(new Event('smarttask-refresh'))} />}
  </div>
}
