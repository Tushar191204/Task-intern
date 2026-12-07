import { ArrowRight, Check, CheckSquare, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Landing() {
  return <div className="landing">
    <nav className="landing-nav"><Link to="/" className="brand"><span><CheckSquare size={20} /></span> SmartTask</Link><div><Link to="/signin" className="text-button">Sign in</Link><Link to="/signup" className="primary-button">Get started <ArrowRight size={16} /></Link></div></nav>
    <main className="hero-section">
      <div className="hero-copy"><p className="eyebrow">Plan clearly. Finish consistently.</p><h1>Turn priorities into progress.</h1><p className="hero-lead">A focused task workspace for planning work, tracking momentum, and keeping every commitment in view.</p><div className="hero-actions"><Link to="/signup" className="primary-button large">Start for free <ArrowRight size={18} /></Link><Link to="/signin" className="secondary-button large">Sign in</Link></div><div className="trust-row"><span><Check size={15} /> Free to use</span><span><ShieldCheck size={15} /> Secure by default</span></div></div>
      <div className="hero-preview" aria-label="SmartTask dashboard preview">
        <div className="preview-top"><div className="preview-dots"><i /><i /><i /></div><span>Today</span></div>
        <div className="preview-stats"><div><strong>12</strong><span>Total tasks</span></div><div><strong>8</strong><span>Completed</span></div><div><strong>3</strong><span>In progress</span></div></div>
        <div className="preview-list">{[['Website launch','High','In Progress'],['Review quarterly plan','Medium','Pending'],['Publish design system','Low','Completed']].map(([title, priority, status]) => <div className="preview-task" key={title}><div className={`task-check ${status === 'Completed' ? 'done' : ''}`}><Check size={12} /></div><div><strong>{title}</strong><span>{priority} priority</span></div><b className={`status ${status.toLowerCase().replace(' ', '-')}`}>{status}</b></div>)}</div>
      </div>
    </main>
  </div>
}
