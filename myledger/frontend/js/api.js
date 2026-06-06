/**
 * API 请求封装模块
 */

const API_BASE = 'http://localhost:8000';

// ========== Token 管理 ==========
function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
}

function clearToken() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
}

function isLoggedIn() {
    return !!getToken();
}

// ========== 通用请求方法 ==========
async function apiRequest(method, path, body = null) {
    const headers = { 'Content-Type': 'application/json' };
    const token = getToken();
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const config = { method, headers };
    if (body && method !== 'GET') {
        config.body = JSON.stringify(body);
    }

    const response = await fetch(`${API_BASE}${path}`, config);

    if (response.status === 401) {
        clearToken();
        window.location.href = '/login.html';
        throw new Error('登录已过期，请重新登录');
    }

    if (!response.ok) {
        const err = await response.json().catch(() => ({ detail: '请求失败' }));
        throw new Error(err.detail || `HTTP ${response.status}`);
    }

    return response.json();
}

// ========== 认证 API ==========
const AuthAPI = {
    register: (data) => apiRequest('POST', '/api/auth/register', data),
    login: (data) => apiRequest('POST', '/api/auth/login', data),
    logout: () => apiRequest('POST', '/api/auth/logout'),
};

// ========== 用户 API ==========
const UserAPI = {
    getMe: () => apiRequest('GET', '/api/users/me'),
    updateMe: (data) => apiRequest('PUT', '/api/users/me', data),
    changePassword: (data) => apiRequest('PUT', '/api/users/me/password', data),
};

// ========== 账单 API ==========
const BillAPI = {
    list: (params = {}) => {
        const qs = new URLSearchParams();
        Object.entries(params).forEach(([k, v]) => {
            if (v !== null && v !== undefined && v !== '') qs.set(k, v);
        });
        return apiRequest('GET', `/api/bills?${qs.toString()}`);
    },
    create: (data) => apiRequest('POST', '/api/bills', data),
    get: (id) => apiRequest('GET', `/api/bills/${id}`),
    update: (id, data) => apiRequest('PUT', `/api/bills/${id}`, data),
    delete: (id) => apiRequest('DELETE', `/api/bills/${id}`),
};

// ========== 分类 API ==========
const CategoryAPI = {
    list: (type = null) => {
        const qs = type ? `?type=${type}` : '';
        return apiRequest('GET', `/api/categories${qs}`);
    },
    create: (data) => apiRequest('POST', '/api/categories', data),
    update: (id, data) => apiRequest('PUT', `/api/categories/${id}`, data),
    delete: (id) => apiRequest('DELETE', `/api/categories/${id}`),
};

// ========== 分析 API ==========
const AnalysisAPI = {
    overview: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/api/analysis/overview${qs}`);
    },
    categoryPie: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/api/analysis/category-pie${qs}`);
    },
    monthlyTrend: (months = 12) => apiRequest('GET', `/api/analysis/monthly-trend?months=${months}`),
    dailyHeatmap: (year, month) => apiRequest('GET', `/api/analysis/daily-heatmap?year=${year}&month=${month}`),
    ranking: (month = null, topN = 10) => {
        const qs = month ? `?month=${month}&top_n=${topN}` : `?top_n=${topN}`;
        return apiRequest('GET', `/api/analysis/ranking${qs}`);
    },
    comparison: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/api/analysis/comparison${qs}`);
    },
};
