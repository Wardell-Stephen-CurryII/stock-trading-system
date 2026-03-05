"""
交易服务 - 买入/卖出操作、持仓更新
"""
from typing import Dict, Any, List, Optional
from datetime import datetime

from models.asset import Asset
from models.transaction import Transaction
from services.data_service import data_service
from services.market_service import MarketService


class TransactionService:
    """交易服务"""
    
    def __init__(self):
        self.market_service = MarketService()
    
    def buy(self, code: str, name: str, asset_type: str,
            quantity: float, price: float,
            date: str = None, fee: float = 0, note: str = '') -> Dict[str, Any]:
        """
        买入操作
        
        Args:
            code: 资产代码
            name: 资产名称
            asset_type: 资产类型
            quantity: 买入数量
            price: 买入价格
            date: 交易日期
            fee: 手续费
            note: 备注
        
        Returns:
            交易结果
        """
        if quantity <= 0:
            raise ValueError("买入数量必须大于0")
        if price <= 0:
            raise ValueError("买入价格必须大于0")
        
        # 创建交易记录
        transaction = Transaction.create_buy(
            code=code,
            name=name,
            asset_type=asset_type,
            quantity=quantity,
            price=price,
            fee=fee,
            date=date,
            note=note
        )
        
        # 更新持仓
        asset = data_service.get_asset_by_code(code)
        
        if asset:
            # 已有持仓，更新成本
            asset.update_cost(quantity, price)
        else:
            # 新建持仓
            asset = Asset(
                code=code,
                name=name,
                asset_type=asset_type,
                quantity=quantity,
                avg_cost=price,
                total_cost=quantity * price
            )
        
        # 保存数据
        data_service.save_asset(asset)
        data_service.save_transaction(transaction)
        
        return {
            'transaction': transaction.to_dict(),
            'asset': asset.to_dict(),
            'message': f'成功买入 {name}({code}) {quantity}股，成交价 {price}'
        }
    
    def sell(self, code: str, quantity: float, price: float,
             date: str = None, fee: float = 0, note: str = '') -> Dict[str, Any]:
        """
        卖出操作
        
        Args:
            code: 资产代码
            quantity: 卖出数量
            price: 卖出价格
            date: 交易日期
            fee: 手续费
            note: 备注
        
        Returns:
            交易结果
        """
        if quantity <= 0:
            raise ValueError("卖出数量必须大于0")
        if price <= 0:
            raise ValueError("卖出价格必须大于0")
        
        # 检查持仓
        asset = data_service.get_asset_by_code(code)
        if not asset:
            raise ValueError(f"未找到 {code} 的持仓记录")
        
        if quantity > asset.quantity:
            raise ValueError(f"卖出数量({quantity})超过持仓数量({asset.quantity})")
        
        # 计算卖出成本
        sold_cost = asset.reduce_position(quantity)
        
        # 创建交易记录
        transaction = Transaction.create_sell(
            code=code,
            name=asset.name,
            asset_type=asset.asset_type,
            quantity=quantity,
            price=price,
            cost=sold_cost,
            fee=fee,
            date=date,
            note=note
        )
        
        # 保存交易记录
        data_service.save_transaction(transaction)
        
        # 更新或删除持仓
        if asset.quantity > 0:
            data_service.save_asset(asset)
            result_message = f'成功卖出 {asset.name}({code}) {quantity}股，成交价 {price}，已实现盈亏 {transaction.realized_profit:.2f}'
        else:
            data_service.delete_asset(code)
            result_message = f'成功清仓 {asset.name}({code})，已实现盈亏 {transaction.realized_profit:.2f}'
        
        return {
            'transaction': transaction.to_dict(),
            'asset': asset.to_dict() if asset.quantity > 0 else None,
            'realized_profit': transaction.realized_profit,
            'message': result_message
        }
    
    def get_transactions(self, asset_code: str = None,
                         start_date: str = None,
                         end_date: str = None) -> List[Dict[str, Any]]:
        """
        获取交易记录
        
        Args:
            asset_code: 资产代码（可选）
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            交易记录列表
        """
        transactions = data_service.get_all_transactions()
        
        # 过滤
        result = []
        for t in transactions:
            # 按资产代码过滤
            if asset_code and t.asset_code != asset_code:
                continue
            
            # 按日期范围过滤
            if start_date and t.date < start_date:
                continue
            if end_date and t.date > end_date:
                continue
            
            result.append(t.to_dict())
        
        return result
    
    def get_transaction_stats(self) -> Dict[str, Any]:
        """获取交易统计"""
        transactions = data_service.get_all_transactions()
        
        if not transactions:
            return {
                'total_count': 0,
                'buy_count': 0,
                'sell_count': 0,
                'total_buy_amount': 0,
                'total_sell_amount': 0,
                'total_fee': 0,
                'total_realized_profit': 0
            }
        
        buy_count = 0
        sell_count = 0
        total_buy_amount = 0
        total_sell_amount = 0
        total_fee = 0
        total_realized_profit = 0
        
        for t in transactions:
            total_fee += t.fee
            if t.action == 'buy':
                buy_count += 1
                total_buy_amount += t.amount
            else:
                sell_count += 1
                total_sell_amount += t.amount
                if t.realized_profit:
                    total_realized_profit += t.realized_profit
        
        return {
            'total_count': len(transactions),
            'buy_count': buy_count,
            'sell_count': sell_count,
            'total_buy_amount': round(total_buy_amount, 2),
            'total_sell_amount': round(total_sell_amount, 2),
            'total_fee': round(total_fee, 2),
            'total_realized_profit': round(total_realized_profit, 2)
        }
