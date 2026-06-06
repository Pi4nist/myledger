/**
 * API 请求封装模块
 */

// 前后端同端口部署，API 路径直接使用 /api 前缀
const API_BASE = '/api';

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
    register: (data) => apiRequest('POST', '/auth/register', data),
    login: (data) => apiRequest('POST', '/auth/login', data),
    logout: () => apiRequest('POST', '/auth/logout'),
};

// ========== 用户 API ==========
const UserAPI = {
    getMe: () => apiRequest('GET', '/users/me'),
    updateMe: (data) => apiRequest('PUT', '/users/me', data),
    changePassword: (data) => apiRequest('PUT', '/users/me/password', data),
};

// ========== 账单 API ==========
const BillAPI = {
    list: (params = {}) => {
        const qs = new URLSearchParams();
        Object.entries(params).forEach(([k, v]) => {
            if (v !== null && v !== undefined && v !== '') qs.set(k, v);
        });
        return apiRequest('GET', `/bills?${qs.toString()}`);
    },
    create: (data) => apiRequest('POST', '/bills', data),
    get: (id) => apiRequest('GET', `/bills/${id}`),
    update: (id, data) => apiRequest('PUT', `/bills/${id}`, data),
    delete: (id) => apiRequest('DELETE', `/bills/${id}`),
};

// ========== 分类 API ==========
const CategoryAPI = {
    list: (type = null) => {
        const qs = type ? `?type=${type}` : '';
        return apiRequest('GET', `/categories${qs}`);
    },
    create: (data) => apiRequest('POST', '/categories', data),
    update: (id, data) => apiRequest('PUT', `/categories/${id}`, data),
    delete: (id) => apiRequest('DELETE', `/categories/${id}`),
};

// ========== 分析 API ==========
const AnalysisAPI = {
    overview: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/analysis/overview${qs}`);
    },
    categoryPie: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/analysis/category-pie${qs}`);
    },
    monthlyTrend: (months = 12) => apiRequest('GET', `/analysis/monthly-trend?months=${months}`),
    dailyHeatmap: (year, month) => apiRequest('GET', `/analysis/daily-heatmap?year=${year}&month=${month}`),
    ranking: (month = null, topN = 10) => {
        const qs = month ? `?month=${month}&top_n=${topN}` : `?top_n=${topN}`;
        return apiRequest('GET', `/analysis/ranking${qs}`);
    },
    comparison: (month = null) => {
        const qs = month ? `?month=${month}` : '';
        return apiRequest('GET', `/analysis/comparison${qs}`);
    },
};
