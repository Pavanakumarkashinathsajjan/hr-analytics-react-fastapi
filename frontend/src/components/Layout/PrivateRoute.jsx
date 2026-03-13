import { Navigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import Sidebar from './Sidebar'
import Topbar from './Topbar'

export default function PrivateRoute({ children }) {
    const { user } = useAuth()
    if (!user) return <Navigate to="/login" replace />
    return (
        <div className="app-layout">
            <Sidebar />
            <div className="main-area">
                <Topbar />
                <main className="page-content">{children}</main>
            </div>
        </div>
    )
}
