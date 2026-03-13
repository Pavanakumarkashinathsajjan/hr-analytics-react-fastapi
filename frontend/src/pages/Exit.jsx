import { useState } from 'react'
import api from '../api/client'

const INIT_SEARCH = ''
const INIT_FORM = {
    resignation_type: 'Voluntary', resignation_date: '', last_working_day: '',
    attrition_reason: 'Better Opportunity', notice_period: 30,
    exit_interview_completed: true, exit_interview_notes: '',
    manager_feedback_score: 3, rehire_eligible: false, early_attrition: false,
}

export default function Exit() {
    const [empId, setEmpId] = useState(INIT_SEARCH)
    const [emp, setEmp] = useState(null)
    const [exitExists, setExitExists] = useState(false)
    const [form, setForm] = useState(INIT_FORM)
    const [alert, setAlert] = useState(null)
    const [loading, setLoading] = useState(false)
    const [searching, setSearching] = useState(false)

    const searchEmp = async () => {
        if (!empId.trim()) return
        setSearching(true); setEmp(null); setAlert(null); setExitExists(false)
        try {
            const { data } = await api.get(`/employees/${empId.trim()}`)
            setEmp(data)
            // Check if exit already exists
            const ex = await api.get(`/exits/${empId.trim()}`)
            if (ex.data) setExitExists(true)
        } catch (err) {
            setAlert({ type: 'danger', msg: err.response?.data?.detail || 'Employee not found' })
        } finally { setSearching(false) }
    }

    const handle = e => {
        const { name, value, type, checked } = e.target
        setForm(f => ({ ...f, [name]: type === 'checkbox' ? checked : value }))
    }

    const submit = async e => {
        e.preventDefault()
        setAlert(null); setLoading(true)
        try {
            await api.post('/exits', {
                ...form, employee_id: emp.employee_id,
                notice_period: parseInt(form.notice_period),
                manager_feedback_score: parseFloat(form.manager_feedback_score)
            })
            setAlert({ type: 'success', msg: `Exit recorded for ${emp.full_name} (${emp.employee_id})` })
            setEmp(null); setEmpId(''); setForm(INIT_FORM)
        } catch (err) {
            setAlert({ type: 'danger', msg: err.response?.data?.detail || 'Failed to record exit' })
        } finally { setLoading(false) }
    }

    const REASONS = ['Better Opportunity', 'Compensation', 'Work-Life Balance', 'Career Growth',
        'Management Issues', 'Relocation', 'Personal Reasons', 'Health Issues', 'Retirement', 'Other']

    return (
        <div>
            {alert && <div className={`alert alert-${alert.type}`}>{alert.msg}</div>}

            {/* Search */}
            <div className="card" style={{ marginBottom: 20 }}>
                <div className="card-title">Find Employee</div>
                <div style={{ display: 'flex', gap: 12 }}>
                    <input className="form-control" placeholder="Enter Employee ID (e.g. EMP001)"
                        value={empId} onChange={e => setEmpId(e.target.value)}
                        onKeyDown={e => e.key === 'Enter' && searchEmp()}
                        style={{ flex: 1 }} />
                    <button className="btn btn-primary" onClick={searchEmp} disabled={searching}>
                        {searching ? '…' : 'Search'}
                    </button>
                </div>

                {emp && (
                    <div style={{
                        marginTop: 16, padding: 16, background: 'var(--bg-secondary)',
                        borderRadius: 8, border: '1px solid var(--border)'
                    }}>
                        <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap' }}>
                            {[['Employee ID', emp.employee_id], ['Name', emp.full_name],
                            ['Department', emp.department_name], ['Role', emp.role_name],
                            ['Joined', emp.date_of_joining]].map(([l, v]) => (
                                <div key={l}>
                                    <div style={{ fontSize: 11, color: 'var(--text-dim)' }}>{l}</div>
                                    <div style={{ fontWeight: 600 }}>{v || '—'}</div>
                                </div>
                            ))}
                        </div>
                        {exitExists && (
                            <div className="alert alert-warning" style={{ marginTop: 12, marginBottom: 0 }}>
                                This employee already has an exit record.
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Exit Form */}
            {emp && !exitExists && (
                <form onSubmit={submit}>
                    <div className="card" style={{ marginBottom: 20 }}>
                        <div className="card-title">Exit Details</div>
                        <div className="form-grid">
                            <div className="form-group">
                                <label>Resignation Type</label>
                                <select className="form-control" name="resignation_type" value={form.resignation_type} onChange={handle}>
                                    {['Voluntary', 'Involuntary', 'Retirement', 'Death'].map(o => <option key={o}>{o}</option>)}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Attrition Reason</label>
                                <select className="form-control" name="attrition_reason" value={form.attrition_reason} onChange={handle}>
                                    {REASONS.map(o => <option key={o}>{o}</option>)}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Resignation Date</label>
                                <input className="form-control" type="date" name="resignation_date" value={form.resignation_date} onChange={handle} required />
                            </div>
                            <div className="form-group">
                                <label>Last Working Day</label>
                                <input className="form-control" type="date" name="last_working_day" value={form.last_working_day} onChange={handle} required />
                            </div>
                            <div className="form-group">
                                <label>Notice Period (Days)</label>
                                <input className="form-control" type="number" name="notice_period" value={form.notice_period} onChange={handle} />
                            </div>
                            <div className="form-group">
                                <label>Manager Feedback Score (1–5)</label>
                                <input className="form-control" type="number" min={1} max={5} step={0.5} name="manager_feedback_score" value={form.manager_feedback_score} onChange={handle} />
                            </div>
                            <div className="form-group" style={{ gridColumn: '1/-1' }}>
                                <label>Exit Interview Notes</label>
                                <textarea className="form-control" name="exit_interview_notes" value={form.exit_interview_notes}
                                    onChange={handle} rows={3} placeholder="Key feedback from exit interview..." />
                            </div>
                            <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap', alignItems: 'center', gridColumn: '1/-1' }}>
                                {[['exit_interview_completed', 'Exit Interview Completed'],
                                ['rehire_eligible', 'Rehire Eligible'],
                                ['early_attrition', 'Early Attrition (< 6 months)']].map(([n, l]) => (
                                    <label key={n} style={{ display: 'flex', gap: 8, cursor: 'pointer', color: 'var(--text-muted)' }}>
                                        <input type="checkbox" name={n} checked={form[n]} onChange={handle} style={{ width: 16, height: 16 }} />
                                        {l}
                                    </label>
                                ))}
                            </div>
                        </div>
                    </div>
                    <button className="btn btn-danger btn-full" type="submit" disabled={loading}>
                        {loading ? 'Saving…' : 'Record Employee Exit'}
                    </button>
                </form>
            )}
        </div>
    )
}
