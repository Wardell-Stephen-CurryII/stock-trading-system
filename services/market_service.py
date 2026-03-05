"""
本地资产管理服务 - 纯本地静态管理，不连接外部API
所有数据都通过用户输入管理
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import os
from config import DATA_DIR


class MarketService:
    """本地资产管理服务"""
    
    def __init__(self):
        # 资产配置文件路径
        self.assets_file = os.path.join(DATA_DIR, 'assets.json')
        # 本地资产数据库（用于搜索建议）
        self.local_assets = self._load_assets()
    
    def _load_assets(self) -> Dict[str, List[Dict[str, str]]]:
        """从JSON文件加载资产数据"""
        default_assets = {
            'stock': [
                {'code': '600519', 'name': '贵州茅台'},
                {'code': '000858', 'name': '五粮液'},
                {'code': '601318', 'name': '中国平安'},
                {'code': '600036', 'name': '招商银行'},
                {'code': '000333', 'name': '美的集团'},
                {'code': '000651', 'name': '格力电器'},
                {'code': '002415', 'name': '海康威视'},
                {'code': '300750', 'name': '宁德时代'},
                {'code': '002594', 'name': '比亚迪'},
                {'code': '600276', 'name': '恒瑞医药'},
            ],
            'etf': [
                {'code': '510300', 'name': '沪深300ETF'},
                {'code': '510500', 'name': '中证500ETF'},
                {'code': '510050', 'name': '上证50ETF'},
                {'code': '159915', 'name': '创业板ETF'},
                {'code': '512880', 'name': '证券ETF'},
                {'code': '512000', 'name': '券商ETF'},
                {'code': '512010', 'name': '医药ETF'},
                {'code': '512170', 'name': '医疗ETF'},
                {'code': '515790', 'name': '光伏ETF'},
                {'code': '512660', 'name': '军工ETF'},
            ],
            'fund': [
                {'code': '000001', 'name': '华夏成长混合'},
                {'code': '110011', 'name': '易方达中小盘混合'},
                {'code': '161725', 'name': '招商中证白酒指数'},
                {'code': '001875', 'name': '前海开源沪港深优势精选'},
                {'code': '005827', 'name': '易方达蓝筹精选混合'},
                {'code': '003095', 'name': '中欧医疗健康混合A'},
                {'code': '260108', 'name': '景顺长城新兴成长混合'},
                {'code': '519674', 'name': '银河创新成长混合'},
                {'code': '163406', 'name': '兴全合润混合'},
                {'code': '001714', 'name': '工银文体产业股票'},
            ]
        }
        
        try:
            if os.path.exists(self.assets_file):
                with open(self.assets_file, 'r', encoding='utf-8') as f:
                    assets = json.load(f)
                    # 确保所有必要的资产类型都存在
                    for asset_type in ['stock', 'etf', 'fund']:
                        if asset_type not in assets:
                            assets[asset_type] = default_assets.get(asset_type, [])
                    return assets
            else:
                # 如果配置文件不存在，创建默认配置文件
                self._save_assets(default_assets)
                return default_assets
        except Exception as e:
            print(f"加载资产配置文件失败: {e}")
            return default_assets
    
    def _save_assets(self, assets: Dict[str, List[Dict[str, str]]]) -> None:
        """保存资产数据到JSON文件"""
        try:
            with open(self.assets_file, 'w', encoding='utf-8') as f:
                json.dump(assets, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存资产配置文件失败: {e}")
    
    def get_quote(self, code: str, asset_type: str = 'stock') -> Dict[str, Any]:
        """
        获取资产信息（本地版本）
        
        Args:
            code: 资产代码
            asset_type: 资产类型 (stock, etf, lof, fund)
        
        Returns:
            包含资产信息的字典
        """
        # 先检查缓存
        try:
            from services.data_service import data_service
            cached = data_service.get_cached_price(code)
            if cached:
                # 确保有必要的字段
                if 'name' not in cached:
                    # 在本地数据库中查找资产名称
                    asset_info = self._find_local_asset(code, asset_type)
                    if asset_info:
                        cached['name'] = asset_info['name']
                    else:
                        cached['name'] = f'资产-{code}'
                return cached
        except:
            pass
        
        # 在本地数据库中查找资产
        asset_info = self._find_local_asset(code, asset_type)
        
        if asset_info:
            return {
                'code': code,
                'name': asset_info['name'],
                'price': 0,  # 默认价格
                'change': 0,
                'change_pct': 0,
                'asset_type': asset_type,
                'source': 'local',
                'updated_at': datetime.now().isoformat()
            }
        else:
            # 如果找不到，返回基本结构
            return {
                'code': code,
                'name': f'自定义资产-{code}',
                'price': 0,
                'change': 0,
                'change_pct': 0,
                'asset_type': asset_type,
                'source': 'custom',
                'updated_at': datetime.now().isoformat()
            }
    
    def _find_local_asset(self, code: str, asset_type: str) -> Optional[Dict[str, str]]:
        """在本地数据库中查找资产"""
        assets = self.local_assets.get(asset_type, [])
        for asset in assets:
            if asset['code'] == code:
                return asset
        return None
    
    def get_batch_quotes(self, codes: List[str], asset_type: str = 'stock') -> Dict[str, Dict[str, Any]]:
        """批量获取资产信息"""
        results = {}
        for code in codes:
            results[code] = self.get_quote(code, asset_type)
        return results
    
    def search(self, keyword: str, asset_type: str = 'stock') -> List[Dict[str, Any]]:
        """
        搜索资产（本地版本）
        
        Args:
            keyword: 搜索关键词（代码或名称）
            asset_type: 资产类型
        
        Returns:
            搜索结果列表
        """
        results = []
        
        # 获取对应类型的资产列表
        assets = self.local_assets.get(asset_type, [])
        
        # 搜索匹配的资产
        for asset in assets:
            if (keyword.lower() in asset['code'].lower() or 
                keyword.lower() in asset['name'].lower()):
                results.append({
                    'code': asset['code'],
                    'name': asset['name'],
                    'asset_type': asset_type
                })
        
        # 如果没有找到结果，返回空列表
        return results[:20]  # 限制返回数量
    
    def add_custom_asset(self, code: str, name: str, asset_type: str = 'stock') -> bool:
        """
        添加自定义资产到本地数据库
        
        Args:
            code: 资产代码
            name: 资产名称
            asset_type: 资产类型
        
        Returns:
            是否添加成功
        """
        # 检查是否已存在
        existing = self._find_local_asset(code, asset_type)
        if existing:
            return False
        
        # 添加到对应类型的资产列表
        if asset_type not in self.local_assets:
            self.local_assets[asset_type] = []
        
        self.local_assets[asset_type].append({
            'code': code,
            'name': name
        })
        
        # 保存到配置文件
        try:
            self._save_assets(self.local_assets)
            return True
        except Exception as e:
            print(f"保存自定义资产失败: {e}")
            return False
    
    def get_all_assets(self, asset_type: str = None) -> List[Dict[str, str]]:
        """
        获取所有资产
        
        Args:
            asset_type: 资产类型，如果为None则返回所有类型
        
        Returns:
            资产列表
        """
        if asset_type:
            return self.local_assets.get(asset_type, [])
        else:
            all_assets = []
            for assets in self.local_assets.values():
                all_assets.extend(assets)
            return all_assets