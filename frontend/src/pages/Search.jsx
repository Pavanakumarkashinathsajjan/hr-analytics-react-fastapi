import { useState } from 'react'
import api from '../api/client'

export default function Search() {
    const [query, setQuery] = useState('')
    const [results, setResults] = useState([])
    const [selected, setSelected] = useState(null)
    const [loading, setLoading] = useState(false)

    const search = async () => {
        if (!query.trim()) return
        setLoading(true); setSelected(null); setResults([])
        const { data } = await api.get(`/employees/search?q=${encodeURIComponent(query)}`)
        setResults(data); setLoading(false)
    }

    const viewDetail = async (id) => {
        const { data } = await api.get(`/employees/${id}`)
        setSelected(data)
    }

    const fmt = v => v ?? '—'
    const D = ({ label, value }) => (
        <div>
            <div style={{ fontSize: 11, color: 'var(--text-dim)', marginBottom: 2 }}>{label}</div>
            <div style={{ fontWeight: 500 }}>{fmt(value)}</div>
        </div>
    )

    return (
        <div>
            {/* Search Bar */}
            <div className="card" style={{ marginBottom: 20 }}>
                <div style={{ display: 'flex', gap: 12 }}>
                    <input className="form-control" placeholder="Search by Employee ID or Name…"
                        value={query} onChange={e => setQuery(e.target.value)}
                        onKeyDown={e => e.key === 'Enter' && search()} style={{ flex: 1 }} />
                    <button className="btn btn-primary" onClick={search} disabled={loading}>
                        {loading ? '…' : 'Search'}
                    </button>
                </div>
            </div>

            {/* Results table */}
            {results.length > 0 && !selected && (
                <div className="card table-wrapper" style={{ marginBottom: 20 }}>
                    <table>
                        <thead>
                            <tr>
                                {['ID', 'Name', 'Dept', 'Role', 'Salary', 'Status', ''].map(h => <th key={h}>{h}</th>)}
                            </tr>
                        </thead>
                        <tbody>
                            {results.map(r => (
                                <tr key={r.employee_id}>
                                    <td>{r.employee_id}</td>
                                    <td>{r.full_name}</td>
                                    <td>{r.department_name || '—'}</td>
                                    <td>{r.role_name || '—'}</td>
                                    <td>₹{Number(r.salary || 0).toLocaleString()}</td>
                                    <td>
                                        <span className={`badge-pill ${r.attrition_flag ? 'badge-danger' : 'badge-success'}`}>
                                            {r.attrition_flag ? 'Exited' : 'Active'}
                                        </span>
                                    </td>
                                    <td>
                                        <button className="btn btn-outline" style={{ padding: '4px 12px', fontSize: 12 }}
                                            onClick={() => viewDetail(r.employee_id)}>View</button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {results.length === 0 && !loading && query && (
                <div className="alert alert-info">No employees found for "{query}"</div>
            )}

            {/* Detail Card */}
            {selected && (
                <div className="card">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
                        <h3 style={{ fontSize: 16, fontWeight: 700 }}>{selected.full_name}</h3>
                        <div style={{ display: 'flex', gap: 10 }}>
                            <span className={`badge-pill ${selected.attrition_flag ? 'badge-danger' : 'badge-success'}`}>
                                {selected.attrition_flag ? 'Exited' : 'Active'}
                            </span>
                            <button className="btn btn-outline" style={{ padding: '4px 12px', fontSize: 12 }}
                                onClick={() => { setSelected(null) }}>← Back</button>
                        </div>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px,1fr))', gap: 20 }}>
                        <D label="Employee ID" value={selected.employee_id} />
                        <D label="Gender" value={selected.gender} />
                        <D label="Age Band" value={selected.age_band} />
                        <D label="Education" value={selected.education_level} />
                        <D label="Marital Status" value={selected.marital_status} />
                        <D label="Location" value={selected.location} />
                        <D label="Date of Joining" value={selected.date_of_joining} />
                        <D label="Employment Type" value={selected.employment_type} />
                        <D label="Department" value={selected.department_name} />
                        <D label="Role" value={selected.role_name} />
                        <D label="Salary" value={selected.salary ? `₹${Number(selected.salary).toLocaleString()}` : '—'} />
                        <D label="Salary Band" value={selected.salary_band} />
                        <D label="Compa Ratio" value={selected.compa_ratio ? Number(selected.compa_ratio).toFixed(2) : '—'} />
                        <D label="Performance Rating" value={selected.performance_rating} />
                        <D label="Engagement Score" value={selected.overall_engagement_score ? `${Math.round(selected.overall_engagement_score)}/100` : '—'} />
                        <D label="Burnout Risk" value={selected.burnout_risk_flag ? 'Yes' : 'No'} />
                    </div>

                    {selected.attrition_flag === 1 && (
                        <div style={{
                            marginTop: 20, padding: 16, background: 'var(--bg-secondary)',
                            border: '1px solid var(--border)', borderRadius: 8
                        }}>
                            <div style={{ fontWeight: 600, marginBottom: 12 }}>Exit Information</div>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px,1fr))', gap: 16 }}>
                                <D label="Resignation Type" value={selected.resignation_type} />
                                <D label="Attrition Reason" value={selected.attrition_reason} />
                                <D label="Resignation Date" value={selected.resignation_date} />
                                <D label="Last Working Day" value={selected.last_working_day} />
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    )
}
