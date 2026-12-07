import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { CheckSquare } from 'lucide-react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { api } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import { errorMessage } from '../services/api'

const loginSchema = z.object({ email: z.string().email(), password: z.string().min(1) })
const registerSchema = z.object({
  full_name: z.string().trim().min(2, 'Enter your full name'), email: z.string().email(),
  password: z.string().min(8, 'Use at least 8 characters'), confirm_password: z.string(),
}).refine(value => value.password === value.confirm_password, { message: 'Passwords do not match', path: ['confirm_password'] })

export default function Auth() {
  const { mode } = useParams()
  const isRegister = mode === 'signup'
  const navigate = useNavigate()
  const { refreshUser } = useAuth()
  const loginForm = useForm<z.infer<typeof loginSchema>>({ resolver: zodResolver(loginSchema) })
  const registerForm = useForm<z.infer<typeof registerSchema>>({ resolver: zodResolver(registerSchema) })

  const submitLogin = async (values: z.infer<typeof loginSchema>) => {
    try { await api.post('/api/auth/login', values); await refreshUser(); toast.success('Welcome back'); navigate('/dashboard') }
    catch (error: unknown) { toast.error(errorMessage(error, 'Sign in failed')) }
  }
  const submitRegister = async (values: z.infer<typeof registerSchema>) => {
    try { await api.post('/api/auth/register', values); await refreshUser(); toast.success('Account created'); navigate('/dashboard') }
    catch (error: unknown) { toast.error(errorMessage(error, 'Registration failed')) }
  }

  return <div className="auth-page"><Link to="/" className="brand auth-brand"><span><CheckSquare size={20} /></span> SmartTask</Link>
    <div className="auth-card"><p className="eyebrow">{isRegister ? 'Create your workspace' : 'Welcome back'}</p><h1>{isRegister ? 'Start getting things done' : 'Sign in to SmartTask'}</h1>
      {isRegister ? <form onSubmit={registerForm.handleSubmit(submitRegister)}>
        <label>Full name<input {...registerForm.register('full_name')} placeholder="Alex Morgan" />{registerForm.formState.errors.full_name && <span className="field-error">{registerForm.formState.errors.full_name.message}</span>}</label>
        <label>Email address<input type="email" {...registerForm.register('email')} placeholder="alex@example.com" />{registerForm.formState.errors.email && <span className="field-error">{registerForm.formState.errors.email.message}</span>}</label>
        <label>Password<input type="password" {...registerForm.register('password')} placeholder="At least 8 characters" />{registerForm.formState.errors.password && <span className="field-error">{registerForm.formState.errors.password.message}</span>}</label>
        <label>Confirm password<input type="password" {...registerForm.register('confirm_password')} />{registerForm.formState.errors.confirm_password && <span className="field-error">{registerForm.formState.errors.confirm_password.message}</span>}</label>
        <button className="primary-button auth-submit" disabled={registerForm.formState.isSubmitting}>Create account</button>
      </form> : <form onSubmit={loginForm.handleSubmit(submitLogin)}>
        <label>Email address<input type="email" {...loginForm.register('email')} placeholder="alex@example.com" />{loginForm.formState.errors.email && <span className="field-error">{loginForm.formState.errors.email.message}</span>}</label>
        <label>Password<input type="password" {...loginForm.register('password')} placeholder="Your password" />{loginForm.formState.errors.password && <span className="field-error">{loginForm.formState.errors.password.message}</span>}</label>
        <button className="primary-button auth-submit" disabled={loginForm.formState.isSubmitting}>Sign in</button>
      </form>}
      <p className="auth-switch">{isRegister ? 'Already have an account?' : 'New to SmartTask?'} <Link to={isRegister ? '/signin' : '/signup'}>{isRegister ? 'Sign in' : 'Create an account'}</Link></p>
    </div>
  </div>
}
