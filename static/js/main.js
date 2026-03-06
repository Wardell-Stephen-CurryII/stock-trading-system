/**
 * 小嗨的金库系统 - 主JavaScript文件
 */

// 全局工具函数
const Utils = {
    // 格式化金额
    formatMoney(value, decimals = 2) {
        if (value === null || value === undefined) return '--';
        const num = parseFloat(value);
        if (isNaN(num)) return '--';
        return num.toLocaleString('zh-CN', {
            minimumFractionDigits: decimals,
            maximumFractionDigits: decimals
        });
    },

    // 格式化百分比
    formatPercent(value, decimals = 2) {
        if (value === null || value === undefined) return '--';
        const num = parseFloat(value);
        if (isNaN(num)) return '--';
        const sign = num > 0 ? '+' : '';
        return sign + num.toFixed(decimals) + '%';
    },

    // 获取盈亏颜色类
    getProfitClass(value) {
        if (value > 0) return 'profit-positive';
        if (value < 0) return 'profit-negative';
        return 'profit-neutral';
    },

    // 格式化日期
    formatDate(dateStr) {
        if (!dateStr) return '--';
        const date = new Date(dateStr);
        return date.toLocaleDateString('zh-CN');
    },

    // 格式化日期时间
    formatDateTime(dateStr) {
        if (!dateStr) return '--';
        const date = new Date(dateStr);
        return date.toLocaleString('zh-CN');
    },

    // 资产类型名称映射
    assetTypeNames: {
        'stock': '股票',
        'etf': 'ETF',
        'lof': 'LOF',
        'fund': '场外基金'
    },

    // 获取资产类型名称
    getAssetTypeName(type) {
        return this.assetTypeNames[type] || type;
    }
};

// Toast 通知
const Toast = {
    show(message, type = 'info') {
        const toastEl = document.getElementById('toast');
        const toastIcon = document.getElementById('toastIcon');
        const toastTitle = document.getElementById('toastTitle');
        const toastBody = document.getElementById('toastBody');

        // 设置图标和标题
        const configs = {
            'success': { icon: 'bi-check-circle-fill text-success', title: '成功' },
            'error': { icon: 'bi-x-circle-fill text-danger', title: '错误' },
            'warning': { icon: 'bi-exclamation-circle-fill text-warning', title: '警告' },
            'info': { icon: 'bi-info-circle-fill text-primary', title: '提示' }
        };

        const config = configs[type] || configs['info'];
        toastIcon.className = 'bi me-2 ' + config.icon;
        toastTitle.textContent = config.title;
        toastBody.textContent = message;

        const toast = new bootstrap.Toast(toastEl);
        toast.show();
    },

    success(message) { this.show(message, 'success'); },
    error(message) { this.show(message, 'error'); },
    warning(message) { this.show(message, 'warning'); },
    info(message) { this.show(message, 'info'); }
};

// 加载提示
const Loading = {
    show() {
        document.getElementById('loadingOverlay').classList.remove('d-none');
    },
    hide() {
        document.getElementById('loadingOverlay').classList.add('d-none');
    }
};

// API 请求封装
const API = {
    async request(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            const data = await response.json();

            if (!data.success) {
                throw new Error(data.error || '请求失败');
            }

            return data.data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    async get(url) {
        return this.request(url);
    },

    async post(url, body) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(body)
        });
    },

    // 持仓相关
    async getPortfolio() {
        return this.get('/api/portfolio');
    },

    async refreshPortfolio() {
        return this.post('/api/portfolio/refresh');
    },

    async updateAssetPrice(code, price) {
        return this.post('/api/portfolio/update_price', { code, price });
    },

    async getPortfolioSummary() {
        return this.get('/api/portfolio/summary');
    },

    // 交易相关
    async buy(data) {
        return this.post('/api/trade/buy', data);
    },

    async sell(data) {
        return this.post('/api/trade/sell', data);
    },

    async getTransactions(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.get('/api/transactions' + (query ? '?' + query : ''));
    },

    async deleteTransaction(transactionId) {
        return this.request(`/api/transactions/${transactionId}`, {
            method: 'DELETE'
        });
    },

    // 行情相关
    async getQuote(code, type = 'stock') {
        return this.get(`/api/market/quote/${code}?type=${type}`);
    },

    async searchAsset(keyword, type = 'stock') {
        return this.get(`/api/market/search/${keyword}?type=${type}`);
    },

    // 分析相关
    async getProfitAnalysis(period = 'daily') {
        return this.get(`/api/analysis/profit?period=${period}`);
    }
};

// 主题切换
const ThemeManager = {
    init() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        this.setTheme(savedTheme);

        document.getElementById('themeToggle').addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-bs-theme');
            this.setTheme(currentTheme === 'dark' ? 'light' : 'dark');
        });
    },

    setTheme(theme) {
        document.documentElement.setAttribute('data-bs-theme', theme);
        localStorage.setItem('theme', theme);

        const icon = document.getElementById('themeIcon');
        icon.className = theme === 'dark' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
    }
};

// 搜索组件
class AssetSearch {
    constructor(inputId, resultsId, onSelect) {
        this.input = document.getElementById(inputId);
        this.results = document.getElementById(resultsId);
        this.onSelect = onSelect;
        this.debounceTimer = null;

        if (this.input && this.results) {
            this.init();
        }
    }

    init() {
        this.input.addEventListener('input', (e) => {
            clearTimeout(this.debounceTimer);
            this.debounceTimer = setTimeout(() => {
                this.search(e.target.value);
            }, 300);
        });

        this.input.addEventListener('focus', () => {
            if (this.results.children.length > 0) {
                this.results.classList.add('show');
            }
        });

        document.addEventListener('click', (e) => {
            if (!this.input.contains(e.target) && !this.results.contains(e.target)) {
                this.results.classList.remove('show');
            }
        });
    }

    async search(keyword) {
        if (!keyword || keyword.length < 1) {
            this.results.classList.remove('show');
            return;
        }

        try {
            const assetType = document.getElementById('assetType')?.value || 'stock';
            const data = await API.searchAsset(keyword, assetType);
            this.renderResults(data);
        } catch (error) {
            console.error('Search error:', error);
        }
    }

    renderResults(data) {
        if (!data || data.length === 0) {
            this.results.innerHTML = '<div class="search-result-item text-muted">未找到结果</div>';
            this.results.classList.add('show');
            return;
        }

        this.results.innerHTML = data.map(item => `
            <div class="search-result-item" data-code="${item.code}" data-name="${item.name}" data-type="${item.asset_type}">
                <span class="code">${item.code}</span>
                <span class="name">${item.name}</span>
                <span class="type">${Utils.getAssetTypeName(item.asset_type)}</span>
            </div>
        `).join('');

        this.results.querySelectorAll('.search-result-item').forEach(item => {
            item.addEventListener('click', () => {
                const code = item.dataset.code;
                const name = item.dataset.name;
                const type = item.dataset.type;
                this.input.value = code;
                this.results.classList.remove('show');
                if (this.onSelect) {
                    this.onSelect({ code, name, type });
                }
            });
        });

        this.results.classList.add('show');
    }
}

// 页面初始化
document.addEventListener('DOMContentLoaded', () => {
    // 初始化主题
    ThemeManager.init();
});

// 导出到全局
window.Utils = Utils;
window.Toast = Toast;
window.Loading = Loading;
window.API = API;
window.AssetSearch = AssetSearch;
