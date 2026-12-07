export type StorageType = 'MongoDB' | 'PostgreSQL' | 'Both'
export type Priority = 'Low' | 'Medium' | 'High'
export type TaskStatus = 'Pending' | 'In Progress' | 'Completed'

export interface User {
  _id: string
  full_name: string
  email: string
  bio: string
  profile_picture?: string | null
  created_at: string
  updated_at: string
}

export interface Task {
  id: string
  title: string
  description: string
  priority: Priority
  status: TaskStatus
  due_date?: string | null
  storage_type: StorageType
  created_at: string
  updated_at: string
}

export interface TaskPayload {
  title: string
  description: string
  priority: Priority
  status: TaskStatus
  due_date?: string | null
  storage_type: StorageType
}
