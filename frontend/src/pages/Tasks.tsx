import { useEffect, useEffectEvent, useState } from 'react'
import { CalendarDays, CheckCircle2, Pencil, Plus, Search, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import './Tasks.css'
import { api, errorMessage } from '../services/api'
import type { Task } from '../types'
import TaskModal from '../components/TaskModal'

export default function Tasks() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [storage, setStorage] = useState('')
  const [status, setStatus] = useState('')
  const [priority, setPriority] = useState('')
  const [sortBy, setSortBy] = useState('created_at')
  const [sortOrder, setSortOrder] = useState('desc')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [createOpen, setCreateOpen] = useState(false)
  const [editing, setEditing] = useState<Task | null>(null)

  const load = async () => {
    try {
      const params = new URLSearchParams({ page: String(page), page_size: '12', sort_by: sortBy, sort_order: sortOrder })
      if (search) params.set('search', search)
      if (storage) params.set('storage_type', storage)
      if (status) params.set('status', status)
      if (priority) params.set('priority', priority)
      const { data } = await api.get<{ items: Task[]; total: number }>(`/api/tasks?${params}`)
      setTasks(data.items)
      setTotal(data.total)
    } catch (error: unknown) {
      setTasks([])
      setTotal(0)
      toast.error(errorMessage(error, 'Could not load tasks'))
    } finally { setLoading(false) }
  }
  const refreshTasks = useEffectEvent(() => { void load() })
  useEffect(() => {
    const timer = window.setTimeout(() => refreshTasks(), 250)
    const handler = () => refreshTasks()
    window.addEventListener('smarttask-refresh', handler)
    return () => { window.clearTimeout(timer); window.removeEventListener('smarttask-refresh', handler) }
  }, [search, storage, status, priority, sortBy, sortOrder, page])

  const remove = async (task: Task) => {
    if (!window.confirm(`Delete "${task.title}"?`)) return
    try { await api.delete(`/api/tasks/${task.id}`); toast.success('Task deleted'); await load() }
    catch (error: unknown) { toast.error(errorMessage(error, 'Could not delete task')) }
  }
  const complete = async (task: Task) => {
    try { await api.put(`/api/tasks/${task.id}`, { status: 'Completed' }); toast.success('Task completed'); await load() }
    catch (error: unknown) { toast.error(errorMessage(error, 'Could not update task')) }
  }

  return <div className="page"><div className="page-header"><div><p className="eyebrow">Workspace</p><h1>My Tasks</h1><p>Search, filter, and manage every task.</p></div><button className="primary-button" onClick={() => setCreateOpen(true)}><Plus size={18} /> New task</button></div>
    <div className="filters"><label className="search-box"><Search size={17} /><input value={search} onChange={event => { setSearch(event.target.value); setPage(1) }} placeholder="Search tasks..." /></label><select value={storage} onChange={event => { setStorage(event.target.value); setPage(1) }}><option value="">All databases</option><option>MongoDB</option><option>PostgreSQL</option><option>Both</option></select><select value={status} onChange={event => { setStatus(event.target.value); setPage(1) }}><option value="">All statuses</option><option>Pending</option><option>In Progress</option><option>Completed</option></select><select value={priority} onChange={event => { setPriority(event.target.value); setPage(1) }}><option value="">All priorities</option><option>Low</option><option>Medium</option><option>High</option></select><select value={sortBy} onChange={event => setSortBy(event.target.value)}><option value="created_at">Created date</option><option value="due_date">Due date</option><option value="priority">Priority</option><option value="title">Title</option></select><select value={sortOrder} onChange={event => setSortOrder(event.target.value)}><option value="desc">Descending</option><option value="asc">Ascending</option></select></div>
    {loading ? <div className="task-grid">{[1,2,3].map(item => <div className="task-card skeleton" key={item} />)}</div> : tasks.length ? <div className="task-grid">{tasks.map(task => <article className="task-card" key={task.id}><div className="task-card-top"><span className={`priority-badge ${task.priority.toLowerCase()}`}>{task.priority}</span><div className="task-actions">{task.status !== 'Completed' && <button className="icon-button" title="Mark completed" onClick={() => void complete(task)}><CheckCircle2 size={16} /></button>}<button className="icon-button" title="Edit task" onClick={() => setEditing(task)}><Pencil size={16} /></button><button className="icon-button danger" title="Delete task" onClick={() => void remove(task)}><Trash2 size={16} /></button></div></div><h3>{task.title}</h3><p>{task.description || 'No description'}</p><div className="task-meta"><span><CalendarDays size={15} />{task.due_date ? new Date(task.due_date).toLocaleDateString() : 'No due date'}</span><b className={`status ${task.status.toLowerCase().replace(' ', '-')}`}>{task.status}</b></div><div className="storage-line"><span>Stored in</span><strong>{task.storage_type}</strong></div></article>)}</div> : <div className="empty-state panel"><Search size={28} /><h3>No matching tasks</h3><p>Try a different filter or create a new task.</p></div>}
    <div className="pagination"><span>{total ? `${(page - 1) * 12 + 1}-${Math.min(page * 12, total)} of ${total}` : '0 tasks'}</span><div><button className="secondary-button" disabled={page === 1} onClick={() => setPage(current => current - 1)}>Previous</button><button className="secondary-button" disabled={page * 12 >= total} onClick={() => setPage(current => current + 1)}>Next</button></div></div>
    {createOpen && <TaskModal mode="create" onClose={() => setCreateOpen(false)} onSaved={load} />}{editing && <TaskModal mode="edit" task={editing} onClose={() => setEditing(null)} onSaved={load} />}
  </div>
}
