import { useEffect, useState } from 'react'
import { Camera } from 'lucide-react'
import toast from 'react-hot-toast'
import './Profile.css'
import { api } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import { errorMessage } from '../services/api'
import type { User } from '../types'

export default function Profile() {
  const { refreshUser } = useAuth()
  const [profile, setProfile] = useState<User | null>(null)
  const [fullName, setFullName] = useState('')
  const [bio, setBio] = useState('')
  const [picture, setPicture] = useState('')

  useEffect(() => { void api.get<User>('/api/users/profile').then(({ data }) => { setProfile(data); setFullName(data.full_name); setBio(data.bio); setPicture(data.profile_picture || '') }).catch((error: unknown) => toast.error(errorMessage(error, 'Could not load profile'))) }, [])
  return <div className="page"><div className="page-header"><div><p className="eyebrow">Account</p><h1>My Profile</h1><p>Manage your personal information.</p></div></div>
    <div className="profile-layout"><aside className="profile-card"><div className="profile-avatar">{picture ? <img src={picture} alt="Profile" /> : <span>{fullName.charAt(0).toUpperCase()}</span>}<button type="button" className="profile-camera" title="Change profile picture" aria-label="Change profile picture" onClick={() => document.getElementById('profile-picture-url')?.focus()}><Camera size={16} /></button></div><h2>{fullName}</h2><p>{profile?.email}</p><small>Member since {profile ? new Date(profile.created_at).toLocaleDateString() : ''}</small></aside>
      <form className="profile-form panel" onSubmit={async event => { event.preventDefault(); try { await api.put('/api/users/profile', { full_name: fullName, bio, profile_picture: picture || null }); await refreshUser(); toast.success('Profile updated') } catch (error: unknown) { toast.error(errorMessage(error, 'Could not update profile')) } }}>
        <div className="panel-header"><div><p className="eyebrow">Personal details</p><h2>Profile information</h2></div></div>
        <label>Full name<input value={fullName} onChange={event => setFullName(event.target.value)} /></label><label>Email address<input value={profile?.email || ''} disabled /></label><label>Bio<textarea value={bio} onChange={event => setBio(event.target.value)} rows={4} placeholder="Tell us a little about yourself" /></label><label>Profile picture URL<input id="profile-picture-url" type="url" maxLength={2048} value={picture} onChange={event => setPicture(event.target.value)} placeholder="https://..." /></label>
        <div className="form-actions"><button className="primary-button">Save changes</button></div>
      </form>
    </div>
  </div>
}
