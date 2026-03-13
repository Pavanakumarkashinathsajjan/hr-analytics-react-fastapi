import { useEffect, useState } from 'react'
import api from '../api/client'
import {
    BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
    PieChart, Pie, Cell, Legend
} from 'recharts'

const BLUE_THEME = '#3b82f6'
const LIGHT_BLUE = '#93c5fd'
const CARD_BG = '#ffffff'
const BORDER_COLOR = '#cbd5e1'

const COLORS = [BLUE_THEME, LIGHT_BLUE, '#60a5fa', '#2563eb', '#1d4ed8']

const MetricBox = ({ label, value }) => (
    <div style={{
        background: CARD_BG,
        border: `1px solid ${BORDER_COLOR}`,
        padding: '12px 10px',
        textAlign: 'center',
        flex: 1,
        minWidth: '150px'
    }}>
        <div style={{ fontSize: '13px', fontWeight: 'bold', color: '#1e293b', marginBottom: '8px', fontFamily: 'serif' }}>{label}</div>
        <div style={{ fontSize: '22px', fontWeight: '600', color: '#000', fontFamily: 'serif', border: `1px solid ${BORDER_COLOR}`, padding: '4px', margin: '0 5px' }}>
            {value ?? '—'}
        </div>
    </div>
)

const ChartContainer = ({ title, children }) => (
    <div style={{
        background: CARD_BG,
        border: `1px solid ${BORDER_COLOR}`,
        padding: '16px',
        borderRadius: '2px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center'
    }}>
        <div style={{ width: '100%', borderBottom: `1px solid ${BORDER_COLOR}`, marginBottom: '16px' }} />
        <div style={{ width: '100%', height: '220px' }}>
            {children}
        </div>
        <div style={{ fontSize: '14px', fontWeight: 'bold', marginTop: '12px', color: '#334155', fontFamily: 'serif' }}>{title}</div>
    </div>
)

export default function Dashboard() {
    const [summary, setSummary] = useState(null)
    const [deptAttr, setDeptAttr] = useState([])
    const [tenureAttr, setTenureAttr] = useState([])
    const [deptSalary, setDeptSalary] = useState([])
    const [locationDist, setLocationDist] = useState([])
    const [perfAttr, setPerfAttr] = useState([])
    const [engAttr, setEngAttr] = useState([])
    const [locationAttr, setLocationAttr] = useState([])
    const [genderDist, setGenderDist] = useState([])
    const [genderAttr, setGenderAttr] = useState([])

    // Scraped Data
    const [ratingDist, setRatingDist] = useState([])
    const [sentiment, setSentiment] = useState([])
    const [complaints, setComplaints] = useState([])

    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const load = async () => {
            try {
                const [s, da, ta, ds, ld, pa, ea, la, gd, ga, rd, st, tc] = await Promise.all([
                    api.get('/dashboard/summary'),
                    api.get('/dashboard/dept-attrition'),
                    api.get('/dashboard/attrition-by-tenure'),
                    api.get('/dashboard/dept-salary'),
                    api.get('/dashboard/location-dist'),
                    api.get('/dashboard/attrition-by-performance'),
                    api.get('/dashboard/attrition-by-engagement'),
                    api.get('/dashboard/attrition-by-location'),
                    api.get('/dashboard/gender'),
                    api.get('/dashboard/attrition-by-gender'),
                    api.get('/dashboard/review-rating-dist'),
                    api.get('/dashboard/sentiment-score'),
                    api.get('/dashboard/top-complaints')
                ])
                setSummary(s.data)
                setDeptAttr(da.data)
                setTenureAttr(ta.data)
                setDeptSalary(ds.data)
                setLocationDist(ld.data)
                setPerfAttr(pa.data)
                setEngAttr(ea.data)
                setLocationAttr(la.data)
                setGenderDist(gd.data.map(g => ({ name: g.gender, value: g.count })))
                setGenderAttr(ga.data)
                setRatingDist(rd.data)
                setSentiment(st.data.map(i => ({ name: i.sentiment, value: i.count })))
                setComplaints(tc.data)
                setLoading(false)
            } catch (err) {
                console.error(err)
                setLoading(false)
            }
        }
        load()
    }, [])

    if (loading) return <div className="spinner-wrap"><div className="spinner" /></div>

    return (
        <div style={{ background: '#e5e7eb', minHeight: '100vh', padding: '30px', color: '#000', fontFamily: 'serif' }}>
            {/* Header Block */}
            <div style={{
                background: BLUE_THEME,
                color: '#fff',
                padding: '16px',
                textAlign: 'center',
                fontSize: '32px',
                fontWeight: '700',
                marginBottom: '20px',
                border: '1px solid #1e40af'
            }}>
                HR & Workforce Analytics Dashboard
            </div>

            {/* Metrics Row */}
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: '15px', marginBottom: '25px', overflowX: 'auto' }}>
                <MetricBox label="Total Employees" value={summary?.total_employees?.toLocaleString()} />
                <MetricBox label="Attrition Rate" value={`${summary?.attrition_rate ?? 0}%`} />
                <MetricBox label="Avg Performance" value={summary?.avg_performance + " / 5"} />
                <MetricBox label="Avg Tenure" value={summary?.avg_tenure + " Yrs"} />
                <MetricBox label="Review Rating" value={summary?.avg_employee_rating + " / 5"} />
            </div>

            {/* Charts Grid 3x4 */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '20px'
            }}>
                {/* 1. Employees by Location (Bar) */}
                <ChartContainer title="Employees by Location">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={locationDist}>
                            <XAxis dataKey="location" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="count" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 2. Attrition by Location (Bar) */}
                <ChartContainer title="Attrition Rate by Location">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={locationAttr}>
                            <XAxis dataKey="location" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 3. Gender Distribution (Pie) */}
                <ChartContainer title="Gender Distribution">
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={genderDist}
                                dataKey="value" nameKey="name"
                                cx="50%" cy="50%" outerRadius={75}
                            >
                                {genderDist.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                            </Pie>
                            <Tooltip />
                            <Legend wrapperStyle={{ fontSize: '10px' }} />
                        </PieChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 4. Attrition by Gender (Bar) */}
                <ChartContainer title="Attrition Rate by Gender">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={genderAttr}>
                            <XAxis dataKey="gender" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 5. Attrition by Tenure (Bar) */}
                <ChartContainer title="Attrition Rate by Tenure">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={tenureAttr}>
                            <XAxis dataKey="tenure_bucket" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="attrition_rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 6. Attrition by Department (Bar) */}
                <ChartContainer title="Attrition Rate by Department">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={deptAttr} layout="vertical" margin={{ left: 10 }}>
                            <XAxis type="number" tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <YAxis dataKey="department_name" type="category" tick={{ fontSize: 10, fontFamily: 'serif' }} width={60} />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="attrition_rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 7. Avg Salary by Department (Bar) */}
                <ChartContainer title="Avg Salary by Department">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={deptSalary}>
                            <XAxis dataKey="department_name" tick={{ fontSize: 10, fontFamily: 'serif' }} angle={-20} textAnchor="end" height={40} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="avg_salary" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 8. Attrition by Performance (Bar) */}
                <ChartContainer title="Attrition by Performance">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={perfAttr}>
                            <XAxis dataKey="perf_bucket" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="attrition_rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 9. Attrition by Engagement (Bar) */}
                <ChartContainer title="Attrition by Engagement">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={engAttr}>
                            <XAxis dataKey="eng_bucket" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} unit="%" />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="attrition_rate" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* ── SCRAPING INTEGRATION ── */}

                {/* 10. Rating Distribution (Bar) */}
                <ChartContainer title="External Reviews: Rating Dist.">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={ratingDist}>
                            <XAxis dataKey="rating_group" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="count" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 11. Sentiment Score (Pie) */}
                <ChartContainer title="External Reviews: Sentiment">
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={sentiment}
                                dataKey="value" nameKey="name"
                                cx="50%" cy="50%" innerRadius={45} outerRadius={75}
                            >
                                {sentiment.map((entry, i) => (
                                    <Cell key={i} fill={BLUE_THEME} fillOpacity={1 - (i * 0.25)} />
                                ))}
                            </Pie>
                            <Tooltip />
                            <Legend wrapperStyle={{ fontSize: '10px' }} />
                        </PieChart>
                    </ResponsiveContainer>
                </ChartContainer>

                {/* 12. Top Complaints (Bar) */}
                <ChartContainer title="Common External Complaints">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={complaints} layout="vertical" margin={{ left: 10 }}>
                            <XAxis type="number" tick={{ fontSize: 10, fontFamily: 'serif' }} />
                            <YAxis dataKey="complaint" type="category" tick={{ fontSize: 8, fontFamily: 'serif' }} width={80} />
                            <Tooltip cursor={{ fill: 'rgba(59, 130, 246, 0.1)' }} />
                            <Bar dataKey="count" fill={BLUE_THEME} />
                        </BarChart>
                    </ResponsiveContainer>
                </ChartContainer>
            </div>
        </div>
    )
}
