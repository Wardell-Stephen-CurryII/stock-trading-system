"""
数据服务 - JSON文件读写和数据持久化
"""
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import threading

from config import PORTFOLIO_FILE, TRANSACTIONS_FILE, PRICE_CACHE_FILE, DATA_DIR
from models.asset import Asset
from models.transaction import Transaction


class DataService:
    """数据服务类 - 处理JSON文件的读写"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._ensure_data_files()
    
    def _ensure_data_files(self):
        """确保数据目录和文件存在"""
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # 初始化持仓文件
        if not os.path.exists(PORTFOLIO_FILE):
            self._write_json(PORTFOLIO_FILE, {'assets': []})
        
        # 初始化交易记录文件
        if not os.path.exists(TRANSACTIONS_FILE):
            self._write_json(TRANSACTIONS_FILE, {'transactions': []})
        
        # 初始化价格缓存文件
        if not os.path.exists(PRICE_CACHE_FILE):
            self._write_json(PRICE_CACHE_FILE, {'cache': {}, 'updated_at': None})
    
    def _read_json(self, filepath: str) -> Dict[str, Any]:
        """读取JSON文件"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _write_json(self, filepath: str, data: Dict[str, Any]) -> None:
        """写入JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    # ============ 持仓数据操作 ============
    
    def get_all_assets(self) -> List[Asset]:
        """获取所有持仓"""
        data = self._read_json(PORTFOLIO_FILE)
        assets = data.get('assets', [])
        return [Asset.from_dict(a) for a in assets]
    
    def get_asset_by_code(self, code: str) -> Optional[Asset]:
        """根据代码获取持仓"""
        assets = self.get_all_assets()
        for asset in assets:
            if asset.code == code:
                return asset
        return None
    
    def save_asset(self, asset: Asset) -> None:
        """保存或更新持仓"""
        data = self._read_json(PORTFOLIO_FILE)
        assets = data.get('assets', [])
        
        # 查找是否已存在
        found = False
        for i, a in enumerate(assets):
            if a['code'] == asset.code:
                assets[i] = asset.to_dict()
                found = True
                break
        
        if not found:
            assets.append(asset.to_dict())
        
        data['assets'] = assets
        self._write_json(PORTFOLIO_FILE, data)
    
    def delete_asset(self, code: str) -> bool:
        """删除持仓"""
        data = self._read_json(PORTFOLIO_FILE)
        assets = data.get('assets', [])
        
        original_len = len(assets)
        assets = [a for a in assets if a['code'] != code]
        
        if len(assets) < original_len:
            data['assets'] = assets
            self._write_json(PORTFOLIO_FILE, data)
            return True
        return False
    
    # ============ 交易记录操作 ============
    
    def get_all_transactions(self) -> List[Transaction]:
        """获取所有交易记录"""
        data = self._read_json(TRANSACTIONS_FILE)
        transactions = data.get('transactions', [])
        return [Transaction.from_dict(t) for t in transactions]
    
    def get_transactions_by_code(self, code: str) -> List[Transaction]:
        """根据资产代码获取交易记录"""
        all_transactions = self.get_all_transactions()
        return [t for t in all_transactions if t.asset_code == code]
    
    def get_transactions_by_date_range(self, start_date: str = None, 
                                        end_date: str = None) -> List[Transaction]:
        """根据日期范围获取交易记录"""
        all_transactions = self.get_all_transactions()
        
        if not start_date and not end_date:
            return all_transactions
        
        filtered = []
        for t in all_transactions:
            if start_date and t.date < start_date:
                continue
            if end_date and t.date > end_date:
                continue
            filtered.append(t)
        
        return filtered
    
    def save_transaction(self, transaction: Transaction) -> None:
        """保存交易记录"""
        data = self._read_json(TRANSACTIONS_FILE)
        transactions = data.get('transactions', [])
        transactions.append(transaction.to_dict())
        
        # 按日期倒序排序
        transactions.sort(key=lambda x: x['created_at'], reverse=True)
        
        data['transactions'] = transactions
        self._write_json(TRANSACTIONS_FILE, data)
    
    def delete_transaction(self, transaction_id: str) -> bool:
        """删除交易记录"""
        data = self._read_json(TRANSACTIONS_FILE)
        transactions = data.get('transactions', [])
        
        original_len = len(transactions)
        transactions = [t for t in transactions if t['id'] != transaction_id]
        
        if len(transactions) < original_len:
            data['transactions'] = transactions
            self._write_json(TRANSACTIONS_FILE, data)
            return True
        return False
    
    def get_transaction_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """根据ID获取交易记录"""
        data = self._read_json(TRANSACTIONS_FILE)
        transactions = data.get('transactions', [])
        
        for t in transactions:
            if t['id'] == transaction_id:
                return Transaction.from_dict(t)
        return None
    
    # ============ 价格缓存操作 ============
    
    def get_price_cache(self) -> Dict[str, Any]:
        """获取价格缓存"""
        data = self._read_json(PRICE_CACHE_FILE)
        return data.get('cache', {})
    
    def get_cached_price(self, code: str) -> Optional[Dict[str, Any]]:
        """获取单个资产的缓存价格"""
        cache = self.get_price_cache()
        return cache.get(code)
    
    def save_price_cache(self, code: str, price_data: Dict[str, Any]) -> None:
        """保存价格缓存"""
        data = self._read_json(PRICE_CACHE_FILE)
        cache = data.get('cache', {})
        
        price_data['cached_at'] = datetime.now().isoformat()
        cache[code] = price_data
        
        data['cache'] = cache
        data['updated_at'] = datetime.now().isoformat()
        self._write_json(PRICE_CACHE_FILE, data)
    
    def clear_price_cache(self) -> None:
        """清空价格缓存"""
        self._write_json(PRICE_CACHE_FILE, {'cache': {}, 'updated_at': None})


# 全局单例
data_service = DataService()
