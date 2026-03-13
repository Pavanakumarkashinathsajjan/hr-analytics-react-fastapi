import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Login() {
    const { login } = useAuth()
    const navigate = useNavigate()
    const [form, setForm] = useState({ username: '', password: '' })
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)

    const handle = e => setForm(f => ({ ...f, [e.target.name]: e.target.value }))

    const submit = async e => {
        e.preventDefault()
        setError('')
        setLoading(true)
        try {
            await login(form.username, form.password)
            navigate('/')
        } catch (err) {
            setError(err.response?.data?.detail || 'Invalid credentials')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="login-page">
            <div className="login-card">
                <div className="login-logo">
                    <h1>HR Analytics</h1>
                    <p>Insight-driven people management</p>
                </div>

                {error && <div className="alert alert-danger">{error}</div>}

                <form className="login-form" onSubmit={submit}>
                    <div className="form-group">
                        <label>Username</label>
                        <input className="form-control" name="username"
                            placeholder="admin" value={form.username} onChange={handle} required />
                    </div>
                    <div className="form-group">
                        <label>Password</label>
                        <input className="form-control" type="password" name="password"
                            placeholder="••••••••" value={form.password} onChange={handle} required />
                    </div>
                    <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
                        {loading ? 'Signing in…' : 'Sign In'}
                    </button>
                </form>

                {/* <div className="alert alert-info" style={{ marginTop: 20 }}>
                    <span>Default: <strong>admin</strong> / <strong>admin123</strong></span>
                </div> */}
            </div>
        </div>
    )
}
