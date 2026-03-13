import { createContext, useContext, useState, useCallback } from 'react'
import api from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
    const [user, setUser] = useState(() => {
        const u = localStorage.getItem('hr_user')
        return u ? JSON.parse(u) : null
    })

    const login = useCallback(async (username, password) => {
        const { data } = await api.post('/auth/login', { username, password })
        localStorage.setItem('hr_token', data.token)
        localStorage.setItem('hr_user', JSON.stringify({ username: data.username }))
        setUser({ username: data.username })
        return data
    }, [])

    const logout = useCallback(() => {
        localStorage.removeItem('hr_token')
        localStorage.removeItem('hr_user')
        setUser(null)
    }, [])

    return (
        <AuthContext.Provider value={{ user, login, logout }}>
            {children}
        </AuthContext.Provider>
    )
}

export const useAuth = () => useContext(AuthContext)
