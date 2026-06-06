/**
 * 认证相关逻辑
 */

// ========== 页面访问守卫 ==========
function requireAuth() {
    if (!isLoggedIn()) {
        window.location.href = '/login.html';
    }
}

// ========== 侧边栏渲染 ==========
function renderSidebar() {
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';

    const navItems = [
        { href: 'index.html', icon: '📊', label: '仪表盘' },
        { href: 'bills.html', icon: '📝', label: '账单管理' },
        { href: 'analysis.html', icon: '📈', label: '分析面板' },
        { href: 'categories.html', icon: '📂', label: '分类管理' },
        { href: 'settings.html', icon: '⚙️', label: '个人设置' },
    ];

    const sidebarHTML = `
        <div class="sidebar-logo">💰 MyLedger</div>
        <nav class="sidebar-nav">
            ${navItems.map(item => `
                <a href="${item.href}" class="${currentPage === item.href ? 'active' : ''}">
                    <span>${item.icon}</span> ${item.label}
                </a>
            `).join('')}
        </nav>
        <div class="sidebar-user">
            <div class="avatar">${(user.nickname || user.username || 'U')[0].toUpperCase()}</div>
            <div class="info">
                <div class="name">${user.nickname || user.username || '用户'}</div>
                <div class="role">个人账户</div>
            </div>
            <button class="btn btn-outline btn-sm" onclick="handleLogout()" title="退出登录">🚪</button>
        </div>
    `;

    const sidebar = document.getElementById('sidebar');
    if (sidebar) sidebar.innerHTML = sidebarHTML;
}

async function handleLogout() {
    try {
        await AuthAPI.logout();
    } catch (e) { /* ignore */ }
    clearToken();
    window.location.href = '/login.html';
}

// ========== Toast 提示 ==========
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    setTimeout(() => { toast.className = 'toast'; }, 3000);
}

// ========== 金额格式化 ==========
function formatMoney(amount) {
    return '¥' + Number(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

// ========== 日期格式化 ==========
function formatDate(dateStr) {
    if (!dateStr) return '-';
    const d = new Date(dateStr);
    return d.toLocaleDateString('zh-CN');
}

function getToday() {
    return new Date().toISOString().split('T')[0];
}

function getCurrentMonth() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
}
