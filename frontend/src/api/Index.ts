import axios from 'axios'

const http = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL,
    timeout: 8000,
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json'
    }
});

export default http;

//请求拦截器
http.interceptors.request.use(config => {
    return config;
})