import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import {
    MdDashboard, MdPersonAdd, MdExitToApp, MdSearch,
    MdBarChart, MdPsychology, MdRateReview, MdHome,
    MdLogout, MdPerson
} from 'react-icons/md'

const NAV = [
    { to: '/', icon: <MdHome />, label: 'Home' },
    { to: '/dashboard', icon: <MdDashboard />, label: 'Dashboard' },
    { section: 'EMPLOYEES' },
    { to: '/onboarding', icon: <MdPersonAdd />, label: 'Onboarding' },
    { to: '/exit', icon: <MdExitToApp />, label: 'Exit Management' },
    { to: '/search', icon: <MdSearch />, label: 'Employee Search' },
    { section: 'ANALYTICS' },
    // { to: '/eda', icon: <MdBarChart />, label: 'EDA Notebook' },
    { to: '/predictions', icon: <MdPsychology />, label: 'Predictions' },
    { to: '/reviews', icon: <MdRateReview />, label: 'Reviews' },
]

export default function Sidebar() {
    const { user, logout } = useAuth()
    const navigate = useNavigate()

    const handleLogout = () => { logout(); navigate('/login') }

    return (
        <aside className="sidebar">
            <div className="sidebar-logo">
                <h2>HR Analytics</h2>
                <span>Platform v2.0</span>
            </div>

            <nav className="sidebar-nav">
                {NAV.map((item, i) =>
                    item.section
                        ? <div key={i} className="nav-section">{item.section}</div>
                        : (
                            <NavLink
                                key={item.to}
                                to={item.to}
                                end={item.to === '/'}
                                className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
                            >
                                {item.icon} {item.label}
                            </NavLink>
                        )
                )}
            </nav>

            <div className="sidebar-footer">
                <div className="sidebar-user">
                    <div className="avatar"><MdPerson /></div>
                    <div className="sidebar-user-info">
                        <span className="u-name">{user?.username}</span>
                        <span className="u-role">HR Administrator</span>
                    </div>
                </div>
                <button className="btn-logout" onClick={handleLogout}>
                    <MdLogout /> Logout
                </button>
            </div>
        </aside>
    )
}
