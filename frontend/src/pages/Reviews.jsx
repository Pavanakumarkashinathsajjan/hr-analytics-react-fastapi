import { useEffect, useState } from 'react'
import api from '../api/client'

export default function Reviews() {
    const [company, setCompany] = useState('')
    const [platform, setPlatform] = useState('both')
    const [maxRev, setMaxRev] = useState(20)
    const [reviews, setReviews] = useState([])
    const [loading, setLoading] = useState(false)
    const [fetching, setFetching] = useState(false)
    const [alert, setAlert] = useState(null)

    const loadReviews = async () => {
        setFetching(true)
        try { const { data } = await api.get('/reviews'); setReviews(data) }
        catch { setReviews([]) }
        finally { setFetching(false) }
    }

    useEffect(() => { loadReviews() }, [])

    const scrape = async () => {
        if (!company.trim()) { setAlert({ type: 'warning', msg: 'Enter a company name first' }); return }
        setLoading(true); setAlert(null)
        try {
            const { data } = await api.post('/reviews/scrape',
                { company_name: company, platform, max_reviews: parseInt(maxRev) })
            setAlert({ type: 'success', msg: `Scraped ${data.count} reviews for "${company}"` })
            await loadReviews()
        } catch (e) {
            setAlert({ type: 'danger', msg: e.response?.data?.detail || 'Scraping failed' })
        } finally { setLoading(false) }
    }

    const stars = n => '⭐'.repeat(Math.min(Math.round(Number(n)), 5)) || '—'

    return (
        <div>
            {alert && <div className={`alert alert-${alert.type}`}>{alert.msg}</div>}

            <div className="card" style={{ marginBottom: 20 }}>
                <div className="card-title">Scrape Reviews</div>
                <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end' }}>
                    <div className="form-group" style={{ flex: 2, minWidth: 200 }}>
                        <label>Company Name</label>
                        <input className="form-control" placeholder="e.g. Google, Infosys…"
                            value={company} onChange={e => setCompany(e.target.value)} />
                    </div>
                    <div className="form-group" style={{ minWidth: 150 }}>
                        <label>Platform</label>
                        <select className="form-control" value={platform} onChange={e => setPlatform(e.target.value)}>
                            <option value="both">Both</option>
                            <option value="glassdoor">Glassdoor</option>
                            <option value="ambitionbox">AmbitionBox</option>
                        </select>
                    </div>
                    <div className="form-group" style={{ minWidth: 120 }}>
                        <label>Max Reviews</label>
                        <input className="form-control" type="number" min={5} max={100}
                            value={maxRev} onChange={e => setMaxRev(e.target.value)} />
                    </div>
                    <button className="btn btn-primary" onClick={scrape} disabled={loading} style={{ marginBottom: 1 }}>
                        {loading ? 'Scraping…' : 'Scrape Now'}
                    </button>
                </div>
                <p style={{ color: 'var(--text-dim)', fontSize: 12, marginTop: 12 }}>
                    Due to anti-bot measures on live sites, reviews are generated as realistic sample data for analysis.
                </p>
            </div>

            <div className="card">
                <div className="card-title">
                    Stored Reviews
                    <span style={{ marginLeft: 12, fontSize: 12, color: 'var(--text-dim)' }}>
                        {fetching ? 'Loading…' : `${reviews.length} reviews`}
                    </span>
                    <button className="btn btn-outline" style={{ marginLeft: 'auto', padding: '4px 12px', fontSize: 12 }}
                        onClick={loadReviews}>Refresh</button>
                </div>

                {fetching ? (
                    <div className="spinner-wrap"><div className="spinner" /></div>
                ) : reviews.length === 0 ? (
                    <div className="alert alert-info">No reviews yet. Use the scraper above to fetch reviews.</div>
                ) : (
                    <div className="table-wrapper">
                        <table>
                            <thead>
                                <tr>
                                    {['Company', 'Platform', 'Rating', 'Title', 'Pros', 'Cons', 'Date'].map(h => <th key={h}>{h}</th>)}
                                </tr>
                            </thead>
                            <tbody>
                                {reviews.slice(0, 100).map((r, i) => (
                                    <tr key={i}>
                                        <td>{r.company_name || '—'}</td>
                                        <td>
                                            <span className="badge-pill badge-info" style={{ fontSize: 10 }}>
                                                {r.platform || '—'}
                                            </span>
                                        </td>
                                        <td title={r.rating}>{stars(r.rating)}</td>
                                        <td style={{ maxWidth: 160, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{r.review_title || '—'}</td>
                                        <td style={{ maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', color: 'var(--text-muted)' }}>{r.pros || '—'}</td>
                                        <td style={{ maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', color: 'var(--text-muted)' }}>{r.cons || '—'}</td>
                                        <td style={{ fontSize: 11, color: 'var(--text-dim)' }}>{r.review_date || '—'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </div>
    )
}
