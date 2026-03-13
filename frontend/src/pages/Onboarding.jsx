import { useEffect, useState } from 'react'
import api from '../api/client'

const INIT = {
    employee_id: '', full_name: '', email: '', phone: '',
    gender: 'Male', date_of_birth: '', education_level: "Bachelor's",
    marital_status: 'Single', date_of_joining: '', employment_type: 'Full-Time',
    location: '', department_id: '', role_name: '', reporting_manager: '',
    salary: '', market_salary: '', hike_percentage: '10',
    performance_rating: '3.5', job_satisfaction: '6', work_life_balance: '6',
    manager_relationship: '6', career_growth_score: '6', overall_engagement_score: '65',
}

export default function Onboarding() {
    const [form, setForm] = useState(INIT)
    const [depts, setDepts] = useState([])
    const [alert, setAlert] = useState(null)
    const [loading, setLoading] = useState(false)

    useEffect(() => {
        api.get('/employees/departments').then(r => setDepts(r.data)).catch(() => { })
    }, [])

    const handle = e => {
        const { name, value, type, checked } = e.target
        setForm(f => ({ ...f, [name]: type === 'checkbox' ? checked : value }))
    }

    const submit = async e => {
        e.preventDefault()
        setAlert(null); setLoading(true)
        try {
            const payload = {
                ...form,
                department_id: parseInt(form.department_id),
                salary: parseFloat(form.salary),
                market_salary: parseFloat(form.market_salary) || 0,
                hike_percentage: parseFloat(form.hike_percentage) || 0,
                performance_rating: parseFloat(form.performance_rating),
                job_satisfaction: parseInt(form.job_satisfaction),
                work_life_balance: parseInt(form.work_life_balance),
                manager_relationship: parseInt(form.manager_relationship),
                career_growth_score: parseInt(form.career_growth_score),
                overall_engagement_score: parseFloat(form.overall_engagement_score),
            }
            await api.post('/employees', payload)
            setAlert({ type: 'success', msg: `Employee ${form.employee_id} onboarded successfully!` })
            setForm(INIT)
        } catch (err) {
            setAlert({ type: 'danger', msg: `${err.response?.data?.detail || 'Failed to onboard employee'}` })
        } finally { setLoading(false) }
    }

    const SliderField = ({ name, label, min = 1, max = 10 }) => (
        <div className="form-group">
            <div className="slider-label">
                <label>{label}</label>
                <span>{form[name]}</span>
            </div>
            <input type="range" name={name} min={min} max={max} step="0.5"
                value={form[name]} onChange={handle} />
        </div>
    )

    return (
        <div>
            {alert && <div className={`alert alert-${alert.type}`}>{alert.msg}</div>}

            <form onSubmit={submit}>
                <div className="card" style={{ marginBottom: 20 }}>
                    <div className="card-title">Personal Information</div>
                    <div className="form-grid">
                        {[['employee_id', 'Employee ID', 'text'], ['full_name', 'Full Name', 'text'],
                        ['email', 'Email', 'email'], ['phone', 'Phone', 'text'], ['location', 'Location', 'text']].map(([n, l, t]) => (
                            <div className="form-group" key={n}>
                                <label>{l}</label>
                                <input className="form-control" type={t} name={n} value={form[n]} onChange={handle} required={['employee_id', 'full_name'].includes(n)} />
                            </div>
                        ))}
                        {[['gender', ['Male', 'Female', 'Other']], ['marital_status', ['Single', 'Married', 'Divorced']],
                        ['education_level', ["High School", "Bachelor's", "Master's", "PhD"]],
                        ['employment_type', ['Full-Time', 'Part-Time', 'Contract', 'Intern']],
                        ].map(([n, opts]) => (
                            <div className="form-group" key={n}>
                                <label>{n.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</label>
                                <select className="form-control" name={n} value={form[n]} onChange={handle}>
                                    {opts.map(o => <option key={o}>{o}</option>)}
                                </select>
                            </div>
                        ))}
                        <div className="form-group">
                            <label>Date of Birth</label>
                            <input className="form-control" type="date" name="date_of_birth" value={form.date_of_birth} onChange={handle} required />
                        </div>
                        <div className="form-group">
                            <label>Date of Joining</label>
                            <input className="form-control" type="date" name="date_of_joining" value={form.date_of_joining} onChange={handle} required />
                        </div>
                    </div>
                </div>

                <div className="card" style={{ marginBottom: 20 }}>
                    <div className="card-title">Employment Details</div>
                    <div className="form-grid">
                        <div className="form-group">
                            <label>Department</label>
                            <select className="form-control" name="department_id" value={form.department_id} onChange={handle} required>
                                <option value="">— Select Department —</option>
                                {depts.map(d => <option key={d.department_id} value={d.department_id}>{d.department_name}</option>)}
                            </select>
                        </div>
                        {[['role_name', 'Role / Job Title'], ['reporting_manager', 'Reporting Manager']].map(([n, l]) => (
                            <div className="form-group" key={n}>
                                <label>{l}</label>
                                <input className="form-control" name={n} value={form[n]} onChange={handle} />
                            </div>
                        ))}
                        {[['salary', 'Salary (₹ Annual)'], ['market_salary', 'Market Salary (₹)']].map(([n, l]) => (
                            <div className="form-group" key={n}>
                                <label>{l}</label>
                                <input className="form-control" type="number" name={n} value={form[n]} onChange={handle} required={n === 'salary'} />
                            </div>
                        ))}
                        <div className="form-group">
                            <label>Hike % at Joining</label>
                            <input className="form-control" type="number" name="hike_percentage" value={form.hike_percentage} onChange={handle} />
                        </div>
                    </div>
                </div>

                <div className="card" style={{ marginBottom: 20 }}>
                    <div className="card-title">Performance & Engagement</div>
                    <div className="form-grid">
                        <SliderField name="performance_rating" label="Performance Rating (1–5)" min={1} max={5} />
                        <SliderField name="job_satisfaction" label="Job Satisfaction (1–10)" />
                        <SliderField name="work_life_balance" label="Work-Life Balance (1–10)" />
                        <SliderField name="manager_relationship" label="Manager Relationship (1–10)" />
                        <SliderField name="career_growth_score" label="Career Growth Score (1–10)" />
                        <SliderField name="overall_engagement_score" label="Overall Engagement Score (0–100)" min={0} max={100} />
                    </div>
                </div>

                <button className="btn btn-primary btn-full" type="submit" disabled={loading}>
                    {loading ? 'Saving…' : 'Onboard Employee'}
                </button>
            </form>
        </div>
    )
}
