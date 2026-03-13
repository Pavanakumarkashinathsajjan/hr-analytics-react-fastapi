import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'

const MetricCard = ({ label, value, icon, color }) => (
    <div className="metric-card">
        <div className="metric-label">{label}</div>
        <div className="metric-value" style={{ color }}>{value ?? '—'}</div>
        <div className="metric-icon">{icon}</div>
    </div>
)

export default function Home() {
    const { user } = useAuth()
    const navigate = useNavigate()
    const [stats, setStats] = useState(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        api.get('/dashboard/summary').then(r => { setStats(r.data); setLoading(false) }).catch(() => setLoading(false))
    }, [])

    const QUICK_LINKS = [
        { label: 'Onboard Employee', to: '/onboarding', color: '#667eea' },
        { label: 'Record Exit', to: '/exit', color: '#e74c3c' },
        { label: 'View Dashboard', to: '/dashboard', color: '#27ae60' },
        { label: 'Search Employee', to: '/search', color: '#f39c12' },
        { label: 'Churn Prediction', to: '/predictions', color: '#764ba2' },
        { label: 'Review Scraper', to: '/reviews', color: '#3498db' },
    ]

    return (
        <div>
            <div style={{ marginBottom: 28 }}>
                <h2 style={{ fontSize: 22, fontWeight: 700 }}>
                    Welcome back, {user?.username}!
                </h2>
                <p style={{ color: 'var(--text-muted)', marginTop: 4 }}>
                    Here's your HR overview for today
                </p>
            </div>

            {loading ? (
                <div className="spinner-wrap"><div className="spinner" /></div>
            ) : (
                <div className="metrics-grid">
                    <MetricCard label="Total Employees" value={stats?.total_employees} icon="" color="#667eea" />
                    <MetricCard label="Active Employees" value={stats?.active_employees} icon="" color="#27ae60" />
                    <MetricCard label="Total Exits" value={stats?.total_exits} icon="" color="#e74c3c" />
                    <MetricCard label="Attrition Rate" value={stats ? `${stats.attrition_rate}%` : '—'} icon="" color="#f39c12" />
                </div>
            )}

            <div className="section-title" style={{ marginTop: 8, marginBottom: 16 }}>
                Quick Actions
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 14 }}>
                {QUICK_LINKS.map(l => (
                    <button key={l.to}
                        className="btn btn-outline"
                        style={{
                            padding: '14px 16px', fontSize: 13, borderColor: l.color, color: l.color,
                            justifyContent: 'flex-start', gap: 8
                        }}
                        onClick={() => navigate(l.to)}
                    >
                        {l.label}
                    </button>
                ))}
            </div>

            <div className="card" style={{ marginTop: 28 }}>
                <div className="card-title">Platform Overview</div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16 }}>
                    {[
                        { title: 'Employee Lifecycle', items: ['Track onboarding & exits', 'Complete history', 'Real-time updates'] },
                        { title: 'Analytics', items: ['Department-level KPIs', 'EDA visualizations', 'Attrition trends'] },
                        { title: 'ML Insights', items: ['Churn prediction model', 'Flight risk scoring', 'Feature importance'] },
                    ].map(s => (
                        <div key={s.title}>
                            <div style={{ fontWeight: 600, marginBottom: 8 }}>{s.title}</div>
                            <ul style={{ paddingLeft: 16, color: 'var(--text-muted)', fontSize: 13 }}>
                                {s.items.map(i => <li key={i}>{i}</li>)}
                            </ul>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}
