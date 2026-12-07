import { useEffect, useState } from 'react'
import { Moon, Sun } from 'lucide-react'

export default function Settings() {
  const [dark, setDark] = useState(() => localStorage.getItem('smarttask-theme') === 'dark')
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('smarttask-theme', dark ? 'dark' : 'light')
  }, [dark])

  return <div className="page"><div className="page-header"><div><p className="eyebrow">Preferences</p><h1>Settings</h1><p>Personalize your SmartTask experience.</p></div></div>
    <section className="settings-panel panel"><div><h3>Appearance</h3><p>Choose the interface theme.</p></div><button className="theme-toggle" onClick={() => setDark(value => !value)} aria-label="Toggle theme">{dark ? <Moon size={18} /> : <Sun size={18} />}<span>{dark ? 'Dark mode' : 'Light mode'}</span></button></section>
  </div>
}
