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
    
    def delete_transaction(self, transaction_id: str) -> Dict[str, Any]:
        """
        删除交易记录
        
        Args:
            transaction_id: 交易记录ID
        
        Returns:
            删除结果
        """
        # 获取交易记录
        transaction = data_service.get_transaction_by_id(transaction_id)
        if not transaction:
            raise ValueError(f"未找到ID为 {transaction_id} 的交易记录")
        
        # 获取资产信息
        asset = data_service.get_asset_by_code(transaction.asset_code)
        
        # 根据交易类型处理持仓
        if transaction.action == 'buy':
            # 删除买入交易：需要从持仓中减去相应的数量和成本
            if asset:
                # 计算要减去的成本
                cost_to_remove = transaction.quantity * transaction.price
                
                # 如果持仓数量等于或小于交易数量，删除持仓
                if asset.quantity <= transaction.quantity:
                    data_service.delete_asset(transaction.asset_code)
                    asset = None
                else:
                    # 更新持仓：减少数量和成本
                    # 重新计算平均成本
                    total_cost = asset.total_cost - cost_to_remove
                    new_quantity = asset.quantity - transaction.quantity
                    new_avg_cost = total_cost / new_quantity if new_quantity > 0 else 0
                    
                    asset.quantity = new_quantity
                    asset.avg_cost = new_avg_cost
                    asset.total_cost = total_cost
                    
                    data_service.save_asset(asset)
        
        elif transaction.action == 'sell':
            # 删除卖出交易：需要将卖出的数量加回持仓，并调整成本
            if asset:
                # 将卖出的数量加回持仓
                asset.quantity += transaction.quantity
                
                # 重新计算平均成本（卖出交易会减少成本，所以删除时需要加回成本）
                # 注意：卖出时的成本是当时卖出的持仓成本，不是交易价格
                # 这里简化处理：将卖出的数量按当前平均成本加回
                cost_to_add = transaction.quantity * asset.avg_cost
                asset.total_cost += cost_to_add
                
                data_service.save_asset(asset)
            else:
                # 如果持仓不存在，重新创建持仓
                # 注意：卖出交易会减少成本，所以删除时需要重新计算
                # 这里简化处理：使用交易价格作为成本
                new_asset = Asset(
                    code=transaction.asset_code,
                    name=transaction.asset_name,
                    asset_type=transaction.asset_type,
                    quantity=transaction.quantity,
                    avg_cost=transaction.price,
                    total_cost=transaction.amount
                )
                data_service.save_asset(new_asset)
                asset = new_asset
        
        # 删除交易记录
        success = data_service.delete_transaction(transaction_id)
        
        if not success:
            raise ValueError("删除交易记录失败")
        
        return {
            'success': True,
            'transaction': transaction.to_dict(),
            'asset': asset.to_dict() if asset else None,
            'message': f'成功删除交易记录: {transaction.asset_name}({transaction.asset_code}) {transaction.action} {transaction.quantity}股'
        }
