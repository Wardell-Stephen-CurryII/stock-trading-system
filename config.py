"""
股票投资管理系统配置文件
"""
import os

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# 数据文件路径
PORTFOLIO_FILE = os.path.join(DATA_DIR, 'portfolio.json')
TRANSACTIONS_FILE = os.path.join(DATA_DIR, 'transactions.json')
PRICE_CACHE_FILE = os.path.join(DATA_DIR, 'price_cache.json')

# Flask配置
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = True
    
# 价格缓存过期时间（秒）
PRICE_CACHE_EXPIRY = 60  # 1分钟

# 资产类型
ASSET_TYPES = {
    'stock': '股票',
    'etf': '场内基金(ETF)',
    'lof': '场内基金(LOF)',
    'fund': '场外基金'
}

# 交易类型
TRANSACTION_ACTIONS = {
    'buy': '买入',
    'sell': '卖出'
}
