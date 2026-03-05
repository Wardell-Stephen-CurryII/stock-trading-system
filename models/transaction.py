"""
交易记录模型
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class Transaction:
    """交易记录模型"""
    asset_code: str                    # 资产代码
    asset_name: str                    # 资产名称
    asset_type: str                    # 资产类型
    action: str                        # 交易类型: buy/sell
    quantity: float                    # 交易数量
    price: float                       # 交易价格
    amount: float                      # 交易金额
    id: str = field(default_factory=lambda: str(uuid.uuid4()))  # 唯一ID
    fee: float = 0.0                   # 手续费
    date: str = field(default_factory=lambda: datetime.now().strftime('%Y-%m-%d'))  # 交易日期
    note: str = ''                     # 备注
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())  # 创建时间
    
    # 卖出时的额外信息
    realized_profit: Optional[float] = None  # 已实现盈亏（卖出时）
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'id': self.id,
            'asset_code': self.asset_code,
            'asset_name': self.asset_name,
            'asset_type': self.asset_type,
            'action': self.action,
            'quantity': self.quantity,
            'price': self.price,
            'amount': self.amount,
            'fee': self.fee,
            'date': self.date,
            'note': self.note,
            'created_at': self.created_at,
            'realized_profit': self.realized_profit
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        """从字典创建实例"""
        return cls(
            id=data.get('id', str(uuid.uuid4())),
            asset_code=data['asset_code'],
            asset_name=data['asset_name'],
            asset_type=data['asset_type'],
            action=data['action'],
            quantity=data['quantity'],
            price=data['price'],
            amount=data['amount'],
            fee=data.get('fee', 0.0),
            date=data.get('date', datetime.now().strftime('%Y-%m-%d')),
            note=data.get('note', ''),
            created_at=data.get('created_at', datetime.now().isoformat()),
            realized_profit=data.get('realized_profit')
        )
    
    @classmethod
    def create_buy(cls, code: str, name: str, asset_type: str, 
                   quantity: float, price: float, 
                   fee: float = 0, date: str = None, note: str = '') -> 'Transaction':
        """创建买入交易"""
        return cls(
            asset_code=code,
            asset_name=name,
            asset_type=asset_type,
            action='buy',
            quantity=quantity,
            price=price,
            amount=quantity * price,
            fee=fee,
            date=date or datetime.now().strftime('%Y-%m-%d'),
            note=note
        )
    
    @classmethod
    def create_sell(cls, code: str, name: str, asset_type: str,
                    quantity: float, price: float, cost: float,
                    fee: float = 0, date: str = None, note: str = '') -> 'Transaction':
        """创建卖出交易"""
        amount = quantity * price
        realized_profit = amount - cost - fee
        return cls(
            asset_code=code,
            asset_name=name,
            asset_type=asset_type,
            action='sell',
            quantity=quantity,
            price=price,
            amount=amount,
            fee=fee,
            date=date or datetime.now().strftime('%Y-%m-%d'),
            note=note,
            realized_profit=realized_profit
        )
