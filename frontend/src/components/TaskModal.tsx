import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { X } from 'lucide-react'
import toast from 'react-hot-toast'
import { api, errorMessage } from '../services/api'
import type { Task } from '../types'

const schema = z.object({
  title: z.string().trim().min(1, 'Title is required').max(200),
  description: z.string().max(5000),
  priority: z.enum(['Low', 'Medium', 'High']),
  status: z.enum(['Pending', 'In Progress', 'Completed']),
  due_date: z.string().optional(),
  storage_type: z.enum(['MongoDB', 'PostgreSQL', 'Both']),
})
type FormValues = z.infer<typeof schema>

interface Props {
  mode: 'create' | 'edit'
  task?: Task
  onClose: () => void
  onSaved?: () => void
}

export default function TaskModal({ mode, task, onClose, onSaved }: Props) {
  const { register, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { title: '', description: '', priority: 'Medium', status: 'Pending', due_date: '' },
  })

  useEffect(() => {
    if (task) reset({
      title: task.title, description: task.description, priority: task.priority,
      status: task.status, due_date: task.due_date ? task.due_date.slice(0, 16) : '',
      storage_type: task.storage_type,
    })
  }, [task, reset])

  const submit = async (values: FormValues) => {
    const payload = {
      ...values,
      due_date: values.due_date ? new Date(values.due_date).toISOString() : null,
    }
    try {
      if (mode === 'edit' && task) {
        await api.put(`/api/tasks/${task.id}`, payload)
        toast.success('Task updated')
      } else {
        await api.post('/api/tasks', payload)
        toast.success('Task created')
      }
      onSaved?.()
      window.dispatchEvent(new Event('smarttask-refresh'))
      onClose()
    } catch (error: unknown) {
      toast.error(errorMessage(error, 'Could not save task'))
    }
  }

  return <div className="modal-backdrop" role="presentation" onMouseDown={event => event.target === event.currentTarget && onClose()}>
    <div className="modal" role="dialog" aria-modal="true">
      <div className="modal-header"><div><p className="eyebrow">Task details</p><h2>{mode === 'create' ? 'Create new task' : 'Edit task'}</h2></div><button className="icon-button" onClick={onClose}><X size={20} /></button></div>
      <form onSubmit={handleSubmit(submit)}>
        <label>Task title<input {...register('title')} placeholder="What needs to be done?" />{errors.title && <span className="field-error">{errors.title.message}</span>}</label>
        <label>Task description<textarea {...register('description')} rows={4} placeholder="Add context or notes" /></label>
        <div className="form-grid">
          <label>Priority<select {...register('priority')}><option>Low</option><option>Medium</option><option>High</option></select></label>
          <label>Status<select {...register('status')}><option>Pending</option><option>In Progress</option><option>Completed</option></select></label>
        </div>
        <label>Due date<input type="datetime-local" {...register('due_date')} /></label>
        {mode === 'create' && <label>Where do you want to store your task?<select {...register('storage_type')}><option value="" disabled>Choose a database</option><option value="MongoDB">MongoDB</option><option value="PostgreSQL">PostgreSQL</option><option value="Both">Both (MongoDB + PostgreSQL)</option></select>{errors.storage_type && <span className="field-error">Choose a database before creating the task.</span>}</label>}
        {mode === 'edit' && <div className="storage-readonly">Stored in <strong>{task?.storage_type}</strong>. Storage type cannot change during edits.</div>}
        <div className="modal-actions"><button type="button" className="secondary-button" onClick={onClose}>Cancel</button><button className="primary-button" disabled={isSubmitting}>{isSubmitting ? 'Saving...' : mode === 'create' ? 'Create task' : 'Save changes'}</button></div>
      </form>
    </div>
  </div>
}
