import { useState } from 'react'
import api from '../api/client'
import {
    BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
    CartesianGrid, Cell, LineChart, Line
} from 'recharts'

const RECS = (prob, data) => {
    const r = prob >= 0.7 ? ['**Immediate intervention required**'] : []
    if (data.job_satisfaction < 5) r.push('• Schedule 1-on-1 — low job satisfaction')
    if (data.work_life_balance < 5) r.push('• Review workload — poor work-life balance')
    if (data.compa_ratio < 0.9) r.push('• Salary review — compa ratio below market')
    if (data.career_growth_score < 5) r.push('• Create L&D plan — low career growth score')
    if (data.tenure_years < 1.5) r.push('• Assign mentor — early tenure flight risk')
    if (!r.length) r.push('Employee appears engaged. Keep up regular check-ins.')
    return r
}

const INIT = {
    tenure_years: 2.5, salary: 600000, hike_percentage: 10, compa_ratio: 1.0,
    performance_rating: 3.5, job_satisfaction: 6, work_life_balance: 6,
    manager_relationship: 6, career_growth_score: 6, overall_engagement_score: 65,
    gender: 'Male', education_level: "Bachelor's", marital_status: 'Single',
    employment_type: 'Full-Time', department_name: 'Engineering',
}

export default function Predictions() {
    const [metrics, setMetrics] = useState(null)
    const [training, setTraining] = useState(false)
    const [form, setForm] = useState(INIT)
    const [result, setResult] = useState(null)
    const [predicting, setPredicting] = useState(false)
    const [alert, setAlert] = useState(null)

    const trainModel = async () => {
        setTraining(true); setAlert(null)
        try {
            const { data } = await api.post('/predictions/train')
            setMetrics(data.metrics)
            setAlert({ type: 'success', msg: 'Model trained successfully!' })
        } catch (e) {
            setAlert({ type: 'danger', msg: e.response?.data?.detail || 'Training failed' })
        } finally { setTraining(false) }
    }

    const predict = async () => {
        setPredicting(true); setResult(null); setAlert(null)
        try {
            const { data } = await api.post('/predictions/predict', form)
            setResult(data)
        } catch (e) {
            setAlert({ type: 'danger', msg: e.response?.data?.detail || 'Prediction failed. Train model first.' })
        } finally { setPredicting(false) }
    }

    const handle = e => {
        const { name, value } = e.target
        setForm(f => ({ ...f, [name]: isNaN(value) ? value : Number(value) }))
    }

    const SliderField = ({ name, label, min = 1, max = 10, step = 1 }) => (
        <div className="form-group">
            <div className="slider-label"><label>{label}</label><span>{form[name]}</span></div>
            <input type="range" name={name} min={min} max={max} step={step} value={form[name]} onChange={handle} />
        </div>
    )

    const gaugeColor = p => p >= 0.7 ? '#e74c3c' : p >= 0.4 ? '#f39c12' : '#27ae60'

    return (
        <div>
            {alert && <div className={`alert alert-${alert.type}`}>{alert.msg}</div>}

            {/* Step 1: Train */}
            <div className="card" style={{ marginBottom: 20 }}>
                <div className="card-title">Step 1 — Train / Retrain Model</div>
                <div style={{ display: 'flex', gap: 16, alignItems: 'center', flexWrap: 'wrap' }}>
                    <div style={{ flex: 1, color: 'var(--text-muted)', fontSize: 13 }}>
                        Logistic Regression trained on current MySQL data. Retrain to pick up new employees.
                    </div>
                    <button className="btn btn-primary" onClick={trainModel} disabled={training}>
                        {training ? 'Training…' : 'Train Model'}
                    </button>
                </div>

                {metrics && (
                    <div style={{ marginTop: 20 }}>
                        <div className="metrics-grid" style={{ marginBottom: 20 }}>
                            {[['Accuracy', `${(metrics.accuracy * 100).toFixed(1)}%`],
                            ['ROC-AUC', metrics.roc_auc?.toFixed(4)],
                            ['CV AUC', metrics.cv_auc_mean?.toFixed(4)],
                            ['Algorithm', 'Logistic Regression'],
                            ].map(([l, v]) => (
                                <div className="metric-card" key={l}>
                                    <div className="metric-label">{l}</div>
                                    <div className="metric-value" style={{ fontSize: 20 }}>{v}</div>
                                </div>
                            ))}
                        </div>

                        <div className="charts-grid">
                            <div className="chart-card">
                                <div className="chart-title">Feature Importance</div>
                                <ResponsiveContainer width="100%" height={280}>
                                    <BarChart data={metrics.feature_importance?.slice(0, 10)} layout="vertical"
                                        margin={{ left: 120, right: 20 }}>
                                        <CartesianGrid strokeDasharray="3 3" stroke="#2a2f4a" horizontal={false} />
                                        <XAxis type="number" tick={{ fill: '#8892b0', fontSize: 11 }} />
                                        <YAxis dataKey="feature" type="category" tick={{ fill: '#8892b0', fontSize: 10 }} width={120} />
                                        <Tooltip contentStyle={{ background: '#1c2033', border: '1px solid #2a2f4a', borderRadius: 8 }} />
                                        <Bar dataKey="coefficient" radius={[0, 4, 4, 0]}>
                                            {metrics.feature_importance?.slice(0, 10).map((d, i) => (
                                                <Cell key={i} fill={d.coefficient > 0 ? '#e74c3c' : '#27ae60'} />
                                            ))}
                                        </Bar>
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>

                            {metrics.roc_curve && (
                                <div className="chart-card">
                                    <div className="chart-title">ROC Curve (AUC = {metrics.roc_auc?.toFixed(3)})</div>
                                    <ResponsiveContainer width="100%" height={280}>
                                        <LineChart data={metrics.roc_curve} margin={{ left: -10 }}>
                                            <CartesianGrid strokeDasharray="3 3" stroke="#2a2f4a" />
                                            <XAxis dataKey="fpr" name="FPR" tick={{ fill: '#8892b0', fontSize: 11 }} label={{ value: 'FPR', position: 'insideBottom', fill: '#8892b0' }} />
                                            <YAxis tick={{ fill: '#8892b0', fontSize: 11 }} label={{ value: 'TPR', angle: -90, position: 'insideLeft', fill: '#8892b0' }} />
                                            <Tooltip contentStyle={{ background: '#1c2033', border: '1px solid #2a2f4a', borderRadius: 8 }} />
                                            <Line dataKey="tpr" stroke="#667eea" dot={false} strokeWidth={2} />
                                        </LineChart>
                                    </ResponsiveContainer>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>

            {/* Step 2: Predict */}
            <div className="card" style={{ marginBottom: 20 }}>
                <div className="card-title">Step 2 — Predict Attrition for an Employee</div>
                <div className="form-grid" style={{ marginBottom: 16 }}>
                    <SliderField name="tenure_years" label="Tenure (Years)" min={0} max={40} step={0.5} />
                    <SliderField name="performance_rating" label="Performance Rating (1–5)" min={1} max={5} step={0.5} />
                    <SliderField name="job_satisfaction" label="Job Satisfaction (1–10)" />
                    <SliderField name="work_life_balance" label="Work-Life Balance (1–10)" />
                    <SliderField name="manager_relationship" label="Manager Relationship (1–10)" />
                    <SliderField name="career_growth_score" label="Career Growth (1–10)" />
                    <SliderField name="overall_engagement_score" label="Engagement Score (0–100)" min={0} max={100} />

                    {[['salary', 'Salary (₹)', 'number'], ['hike_percentage', 'Last Hike %', 'number'],
                    ['compa_ratio', 'Compa Ratio', 'number']].map(([n, l, t]) => (
                        <div className="form-group" key={n}>
                            <label>{l}</label>
                            <input className="form-control" type={t} name={n} value={form[n]} onChange={handle} />
                        </div>
                    ))}

                    {[['gender', ['Male', 'Female', 'Other']],
                    ['marital_status', ['Single', 'Married', 'Divorced']],
                    ['employment_type', ['Full-Time', 'Part-Time', 'Contract']],
                    ['department_name', ['Engineering', 'Sales', 'HR', 'Finance', 'Marketing', 'Operations']],
                    ].map(([n, opts]) => (
                        <div className="form-group" key={n}>
                            <label>{n.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</label>
                            <select className="form-control" name={n} value={form[n]} onChange={handle}>
                                {opts.map(o => <option key={o}>{o}</option>)}
                            </select>
                        </div>
                    ))}

                    <SliderField name="overall_engagement_score" label="Engagement Score (0–100)" min={0} max={100} />
                </div>

                <button className="btn btn-primary" onClick={predict} disabled={predicting} style={{ width: '100%', justifyContent: 'center' }}>
                    {predicting ? 'Predicting…' : 'Predict Churn Probability'}
                </button>

                {result && (
                    <div style={{ marginTop: 20 }}>
                        <div className="metrics-grid">
                            <div className="metric-card">
                                <div className="metric-label">Churn Probability</div>
                                <div className="metric-value" style={{ color: gaugeColor(result.probability) }}>
                                    {(result.probability * 100).toFixed(1)}%
                                </div>
                            </div>
                            <div className="metric-card">
                                <div className="metric-label">Prediction</div>
                                <div className="metric-value" style={{ fontSize: 18 }}>
                                    {result.prediction ? 'Will Exit' : 'Will Stay'}
                                </div>
                            </div>
                            <div className="metric-card">
                                <div className="metric-label">Risk Level</div>
                                <div className="metric-value" style={{ fontSize: 18, color: gaugeColor(result.probability) }}>
                                    {result.risk_level}
                                </div>
                            </div>
                        </div>

                        <div className="gauge-wrap" style={{ marginTop: 12 }}>
                            <div className="gauge-track">
                                <div className="gauge-fill" style={{
                                    width: `${result.probability * 100}%`,
                                    background: gaugeColor(result.probability)
                                }}>
                                    {(result.probability * 100).toFixed(1)}%
                                </div>
                            </div>
                        </div>

                        <div className="card" style={{ marginTop: 16, background: 'var(--bg-secondary)' }}>
                            <div className="card-title">HR Recommendations</div>
                            {RECS(result.probability, form).map((r, i) => (
                                <p key={i} style={{ color: 'var(--text-muted)', fontSize: 13, marginBottom: 6 }}>{r}</p>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}
