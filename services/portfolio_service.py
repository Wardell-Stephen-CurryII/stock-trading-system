"""
持仓服务 - 持仓管理、成本计算、盈亏分析
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from models.asset import Asset
from services.data_service import data_service
from services.market_service import MarketService


class PortfolioService:
    """持仓管理服务"""
    
    def __init__(self):
        self.market_service = MarketService()
    
    def get_all_assets(self) -> List[Asset]:
        """获取所有持仓"""
        return data_service.get_all_assets()
    
    def get_asset(self, code: str) -> Optional[Asset]:
        """获取单个持仓"""
        return data_service.get_asset_by_code(code)
    
    def get_portfolio_with_prices(self) -> List[Dict[str, Any]]:
        """获取持仓数据（含实时价格和盈亏）"""
        assets = self.get_all_assets()
        result = []
        
        for asset in assets:
            # 获取实时价格
            quote = self.market_service.get_quote(asset.code, asset.asset_type)
            current_price = quote.get('price', 0)
            
            # 计算盈亏
            asset.calculate_profit(current_price)
            
            # 构建返回数据
            data = asset.to_dict(include_calculated=True)
            data['quote'] = quote
            result.append(data)
        
        # 按市值倒序排序
        result.sort(key=lambda x: x.get('market_value', 0) or 0, reverse=True)
        
        return result
    
    def refresh_prices(self) -> List[Dict[str, Any]]:
        """刷新所有持仓的价格"""
        # 清除价格缓存
        data_service.clear_price_cache()
        return self.get_portfolio_with_prices()
    
    def update_asset_price(self, code: str, price: float) -> Optional[Dict[str, Any]]:
        """
        更新持仓的当前价格（用户手动修改）
        
        Args:
            code: 资产代码
            price: 新的当前价格
        
        Returns:
            更新后的持仓数据，如果资产不存在则返回None
        """
        asset = self.get_asset(code)
        if not asset:
            return None
        
        # 保存价格到缓存
        quote = {
            'code': code,
            'price': price,
            'change': 0,
            'change_pct': 0,
            'asset_type': asset.asset_type,
            'source': 'manual',
            'updated_at': datetime.now().isoformat()
        }
        data_service.save_price_cache(code, quote)
        
        # 返回更新后的持仓数据
        return self.get_portfolio_with_prices()
    
    def get_summary(self) -> Dict[str, Any]:
        """获取持仓汇总信息"""
        assets = self.get_all_assets()
        
        if not assets:
            return {
                'total_cost': 0,
                'total_market_value': 0,
                'total_profit': 0,
                'total_profit_rate': 0,
                'today_profit': 0,
                'today_profit_rate': 0,
                'asset_count': 0,
                'type_distribution': {},
                'top_holdings': []
            }
        
        total_cost = 0
        total_market_value = 0
        today_profit = 0
        type_distribution = defaultdict(float)
        holdings_data = []
        
        for asset in assets:
            # 获取实时行情
            quote = self.market_service.get_quote(asset.code, asset.asset_type)
            current_price = quote.get('price', 0)
            prev_close = quote.get('close', current_price)
            
            # 计算盈亏
            asset.calculate_profit(current_price)
            
            # 累加统计
            total_cost += asset.total_cost
            market_value = asset.market_value or 0
            total_market_value += market_value
            
            # 今日盈亏
            if prev_close > 0:
                today_change = (current_price - prev_close) * asset.quantity
                today_profit += today_change
            
            # 资产类型分布
            type_distribution[asset.asset_type] += market_value
            
            # 持仓数据
            holdings_data.append({
                'code': asset.code,
                'name': asset.name,
                'market_value': market_value,
                'profit': asset.profit,
                'profit_rate': asset.profit_rate
            })
        
        # 计算总盈亏率
        total_profit = total_market_value - total_cost
        total_profit_rate = (total_profit / total_cost * 100) if total_cost > 0 else 0
        today_profit_rate = (today_profit / total_market_value * 100) if total_market_value > 0 else 0
        
        # 资产类型分布转为百分比
        type_pct = {}
        for asset_type, value in type_distribution.items():
            type_pct[asset_type] = {
                'value': value,
                'percentage': (value / total_market_value * 100) if total_market_value > 0 else 0
            }
        
        # 按市值排序获取前5持仓
        holdings_data.sort(key=lambda x: x['market_value'], reverse=True)
        top_holdings = holdings_data[:5]
        
        return {
            'total_cost': round(total_cost, 2),
            'total_market_value': round(total_market_value, 2),
            'total_profit': round(total_profit, 2),
            'total_profit_rate': round(total_profit_rate, 2),
            'today_profit': round(today_profit, 2),
            'today_profit_rate': round(today_profit_rate, 2),
            'asset_count': len(assets),
            'type_distribution': type_pct,
            'top_holdings': top_holdings
        }
    
    def get_profit_analysis(self, period: str = 'daily') -> Dict[str, Any]:
        """
        获取收益分析数据
        
        Args:
            period: 时间周期 (daily, weekly, monthly)
        """
        transactions = data_service.get_all_transactions()
        
        if not transactions:
            return {
                'profit_history': [],
                'total_realized_profit': 0,
                'total_buy_amount': 0,
                'total_sell_amount': 0,
                'transaction_count': {'buy': 0, 'sell': 0},
                'asset_profit_rank': []
            }
        
        # 统计已实现收益
        total_realized_profit = 0
        total_buy_amount = 0
        total_sell_amount = 0
        buy_count = 0
        sell_count = 0
        asset_profits = defaultdict(float)
        
        # 按日期统计收益
        daily_profits = defaultdict(float)
        
        for t in transactions:
            if t.action == 'buy':
                total_buy_amount += t.amount
                buy_count += 1
            else:
                total_sell_amount += t.amount
                sell_count += 1
                if t.realized_profit:
                    total_realized_profit += t.realized_profit
                    asset_profits[t.asset_code] += t.realized_profit
                    daily_profits[t.date] += t.realized_profit
        
        # 生成收益历史数据
        profit_history = []
        if daily_profits:
            dates = sorted(daily_profits.keys())
            cumulative = 0
            for date in dates:
                cumulative += daily_profits[date]
                profit_history.append({
                    'date': date,
                    'daily_profit': round(daily_profits[date], 2),
                    'cumulative_profit': round(cumulative, 2)
                })
        
        # 按周期聚合（如果需要）
        if period == 'weekly':
            profit_history = self._aggregate_by_week(profit_history)
        elif period == 'monthly':
            profit_history = self._aggregate_by_month(profit_history)
        
        # 资产收益排行
        asset_profit_rank = [
            {'code': code, 'profit': round(profit, 2)}
            for code, profit in sorted(asset_profits.items(), key=lambda x: x[1], reverse=True)
        ]
        
        # 获取当前持仓的浮动盈亏
        current_summary = self.get_summary()
        
        return {
            'profit_history': profit_history,
            'total_realized_profit': round(total_realized_profit, 2),
            'total_unrealized_profit': current_summary['total_profit'],
            'total_profit': round(total_realized_profit + current_summary['total_profit'], 2),
            'total_buy_amount': round(total_buy_amount, 2),
            'total_sell_amount': round(total_sell_amount, 2),
            'transaction_count': {'buy': buy_count, 'sell': sell_count},
            'asset_profit_rank': asset_profit_rank[:10]
        }
    
    def _aggregate_by_week(self, daily_data: List[Dict]) -> List[Dict]:
        """按周聚合数据"""
        if not daily_data:
            return []
        
        weekly = defaultdict(float)
        for item in daily_data:
            date = datetime.strptime(item['date'], '%Y-%m-%d')
            # 获取周一日期作为周标识
            week_start = date - timedelta(days=date.weekday())
            week_key = week_start.strftime('%Y-%m-%d')
            weekly[week_key] += item['daily_profit']
        
        result = []
        cumulative = 0
        for week in sorted(weekly.keys()):
            cumulative += weekly[week]
            result.append({
                'date': week,
                'profit': round(weekly[week], 2),
                'cumulative_profit': round(cumulative, 2)
            })
        return result
    
    def _aggregate_by_month(self, daily_data: List[Dict]) -> List[Dict]:
        """按月聚合数据"""
        if not daily_data:
            return []
        
        monthly = defaultdict(float)
        for item in daily_data:
            month_key = item['date'][:7]  # YYYY-MM
            monthly[month_key] += item['daily_profit']
        
        result = []
        cumulative = 0
        for month in sorted(monthly.keys()):
            cumulative += monthly[month]
            result.append({
                'date': month,
                'profit': round(monthly[month], 2),
                'cumulative_profit': round(cumulative, 2)
            })
        return result
