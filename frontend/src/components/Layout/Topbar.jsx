import { useLocation } from 'react-router-dom'

const TITLES = {
    '/': 'Home',
    '/dashboard': 'Dashboard',
    '/onboarding': 'Employee Onboarding',
    '/exit': 'Employee Exit',
    '/search': 'Employee Search',
    // '/eda': 'EDA Notebook',
    '/predictions': 'Predictions',
    '/reviews': 'Review Scraper',
}

export default function Topbar() {
    const { pathname } = useLocation()
    const title = TITLES[pathname] || 'HR Analytics'

    return (
        <header className="topbar">
            <h1>{title}</h1>
            <span className="badge">Live</span>
        </header>
    )
}
