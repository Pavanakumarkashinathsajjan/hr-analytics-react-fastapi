import axios from 'axios'

const api = axios.create({
    baseURL: 'http://localhost:8000/api',
    headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use(cfg => {
    const token = localStorage.getItem('hr_token')
    if (token) cfg.headers.Authorization = `Bearer ${token}`
    return cfg
})

// Redirect to login on 401
api.interceptors.response.use(
    res => res,
    err => {
        if (err.response?.status === 401) {
            localStorage.removeItem('hr_token')
            localStorage.removeItem('hr_user')
            window.location.href = '/login'
        }
        return Promise.reject(err)
    }
)

export default api
