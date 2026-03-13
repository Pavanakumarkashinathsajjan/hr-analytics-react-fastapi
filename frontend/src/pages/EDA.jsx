// import { useEffect, useState } from 'react'
// import api from '../api/client'
// import {
//     BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
//     CartesianGrid, Cell,
// } from 'recharts'

// const COLORS = ['#667eea', '#e74c3c', '#27ae60', '#f39c12', '#3498db', '#9b59b6']

// function Heatmap({ data }) {
//     if (!data.length) return null
//     const cols = [...new Set(data.map(d => d.x))]
//     const rows = [...new Set(data.map(d => d.y))]
//     const map = {}
//     data.forEach(d => { map[`${d.x}|${d.y}`] = d.value })
//     const colorFor = v => {
//         const a = Math.abs(v)
//         if (v > 0.3) return `rgba(102,126,234,${Math.min(a, 1).toFixed(2)})`
//         if (v < -0.3) return `rgba(231,76,60,${Math.min(a, 1).toFixed(2)})`
//         return `rgba(150,150,150,0.15)`
//     }
//     return (
//         <div style={{ overflowX: 'auto' }}>
//             <table style={{ borderCollapse: 'collapse', fontSize: 9 }}>
//                 <thead>
//                     <tr><th></th>{cols.map(c => <th key={c} style={{ padding: '2px 4px', color: 'var(--text-dim)', whiteSpace: 'nowrap', maxWidth: 70, overflow: 'hidden' }}>{c}</th>)}</tr>
//                 </thead>
//                 <tbody>
//                     {rows.map(r => (
//                         <tr key={r}>
//                             <td style={{ padding: '2px 8px', color: 'var(--text-dim)', whiteSpace: 'nowrap', maxWidth: 130, overflow: 'hidden' }}>{r}</td>
//                             {cols.map(c => { const v = map[`${c}|${r}`] ?? 0; return <td key={c} style={{ width: 26, height: 26, background: colorFor(v), textAlign: 'center', border: '1px solid var(--bg-secondary)', color: 'white', fontSize: 8 }}>{Math.abs(v) > 0.3 ? v.toFixed(1) : ''}</td> })}
//                         </tr>
//                     ))}
//                 </tbody>
//             </table>
//         </div>
//     )
// }

// export default function EDA() {
//     const [overview, setOverview] = useState(null)
//     const [byDept, setByDept] = useState([])
//     const [tenure, setTenure] = useState([])
//     const [engagement, setEngagement] = useState([])
//     const [corr, setCorr] = useState([])
//     const [loading, setLoading] = useState(true)

//     useEffect(() => {
//         Promise.all([
//             api.get('/eda/overview'),
//             api.get('/eda/attrition-by-dept'),
//             api.get('/eda/tenure'),
//             api.get('/eda/engagement-by-dept'),
//             api.get('/eda/correlation'),
//         ]).then(([ov, bd, tn, eng, cr]) => {
//             setOverview(ov.data); setByDept(bd.data); setTenure(tn.data)
//             setEngagement(eng.data); setCorr(cr.data); setLoading(false)
//         }).catch(() => setLoading(false))
//     }, [])

//     if (loading) return <div className="spinner-wrap"><div className="spinner" /></div>

//     return (
//         <div>
//             <div className="metrics-grid">
//                 {[['Total Records', overview?.total_records ?? 0, '📁'],
//                 ['Exited', overview?.attrition_count ?? 0, '🚪'],
//                 ['Attrition Rate', `${overview?.attrition_rate ?? 0}%`, '📉'],
//                 ['DB Features', overview?.total_features ?? 0, '🔢']
//                 ].map(([l, v, ic]) => (
//                     <div className="metric-card" key={l}>
//                         <div className="metric-label">{l}</div>
//                         <div className="metric-value">{v}</div>
//                         <div className="metric-icon">{ic}</div>
//                     </div>
//                 ))}
//             </div>

//             <div className="charts-grid">
//                 <div className="chart-card">
//                     <div className="chart-title">📊 Attrition Rate by Department</div>
//                     <ResponsiveContainer width="100%" height={240}>
//                         <BarChart data={byDept} margin={{ left: -10 }}>
//                             <CartesianGrid strokeDasharray="3 3" stroke="#2a2f4a" />
//                             <XAxis dataKey="department_name" tick={{ fill: '#8892b0', fontSize: 10 }} angle={-20} textAnchor="end" />
//                             <YAxis tick={{ fill: '#8892b0', fontSize: 11 }} />
//                             <Tooltip contentStyle={{ background: '#1c2033', border: '1px solid #2a2f4a', borderRadius: 8 }} />
//                             <Bar dataKey="attrition_rate" radius={[4, 4, 0, 0]}>
//                                 {byDept.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
//                             </Bar>
//                         </BarChart>
//                     </ResponsiveContainer>
//                 </div>

//                 <div className="chart-card">
//                     <div className="chart-title">⏳ Tenure vs Exits</div>
//                     <ResponsiveContainer width="100%" height={240}>
//                         <BarChart data={tenure} margin={{ left: -10 }}>
//                             <CartesianGrid strokeDasharray="3 3" stroke="#2a2f4a" />
//                             <XAxis dataKey="bucket" tick={{ fill: '#8892b0', fontSize: 11 }} />
//                             <YAxis tick={{ fill: '#8892b0', fontSize: 11 }} />
//                             <Tooltip contentStyle={{ background: '#1c2033', border: '1px solid #2a2f4a', borderRadius: 8 }} />
//                             <Bar dataKey="total" name="Total" fill="#667eea" radius={[4, 4, 0, 0]} />
//                             <Bar dataKey="exited" name="Exited" fill="#e74c3c" radius={[4, 4, 0, 0]} />
//                         </BarChart>
//                     </ResponsiveContainer>
//                 </div>

//                 <div className="chart-card">
//                     <div className="chart-title">💡 Engagement by Department</div>
//                     <ResponsiveContainer width="100%" height={240}>
//                         <BarChart data={engagement} layout="vertical" margin={{ left: 80, right: 20 }}>
//                             <CartesianGrid strokeDasharray="3 3" stroke="#2a2f4a" horizontal={false} />
//                             <XAxis type="number" tick={{ fill: '#8892b0', fontSize: 11 }} />
//                             <YAxis dataKey="department_name" type="category" tick={{ fill: '#8892b0', fontSize: 10 }} width={80} />
//                             <Tooltip contentStyle={{ background: '#1c2033', border: '1px solid #2a2f4a', borderRadius: 8 }} />
//                             <Bar dataKey="avg_engagement" name="Engagement" fill="#27ae60" radius={[0, 4, 4, 0]} />
//                         </BarChart>
//                     </ResponsiveContainer>
//                 </div>

//                 <div className="chart-card" style={{ gridColumn: '1/-1' }}>
//                     <div className="chart-title">🔥 Feature Correlation Matrix</div>
//                     <Heatmap data={corr} />
//                     <p style={{ fontSize: 12, color: 'var(--text-dim)', marginTop: 8 }}>
//                         🔵 Positive &nbsp;|&nbsp; 🔴 Negative &nbsp;|&nbsp;
//                         Target: <strong style={{ color: 'var(--accent)' }}>attrition_flag</strong>
//                     </p>
//                 </div>
//             </div>
//         </div>
//     )
// }
