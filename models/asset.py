"""
资产模型 - 股票/基金持仓
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class Asset:
    """资产/持仓模型"""
    code: str                          # 资产代码
    name: str                          # 资产名称
    asset_type: str                    # 资产类型: stock, etf, lof, fund
    quantity: float                    # 持仓数量
    avg_cost: float                    # 平均成本价
    total_cost: float                  # 总成本
    id: str = field(default_factory=lambda: str(uuid.uuid4()))  # 唯一ID
    created_at: str = field(default_factory=lambda: datetime.now().strftime('%Y-%m-%d'))  # 创建日期
    
    # 以下字段用于展示，不持久化存储
    current_price: Optional[float] = None   # 当前价格
    market_value: Optional[float] = None    # 市值
    profit: Optional[float] = None          # 盈亏金额
    profit_rate: Optional[float] = None     # 盈亏比例
    
    def to_dict(self, include_calculated: bool = False) -> dict:
        """转换为字典"""
        data = {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'asset_type': self.asset_type,
            'quantity': self.quantity,
            'avg_cost': self.avg_cost,
            'total_cost': self.total_cost,
            'created_at': self.created_at
        }
        if include_calculated:
            data.update({
                'current_price': self.current_price,
                'market_value': self.market_value,
                'profit': self.profit,
                'profit_rate': self.profit_rate
            })
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Asset':
        """从字典创建实例"""
        return cls(
            id=data.get('id', str(uuid.uuid4())),
            code=data['code'],
            name=data['name'],
            asset_type=data['asset_type'],
            quantity=data['quantity'],
            avg_cost=data['avg_cost'],
            total_cost=data['total_cost'],
            created_at=data.get('created_at', datetime.now().strftime('%Y-%m-%d'))
        )
    
    def calculate_profit(self, current_price: float) -> None:
        """计算盈亏"""
        self.current_price = current_price
        self.market_value = self.quantity * current_price
        self.profit = self.market_value - self.total_cost
        self.profit_rate = (self.profit / self.total_cost * 100) if self.total_cost > 0 else 0
    
    def update_cost(self, quantity_delta: float, price: float) -> None:
        """更新成本（买入时调用）"""
        new_total_cost = self.total_cost + quantity_delta * price
        new_quantity = self.quantity + quantity_delta
        self.quantity = new_quantity
        self.total_cost = new_total_cost
        self.avg_cost = new_total_cost / new_quantity if new_quantity > 0 else 0
    
    def reduce_position(self, quantity_delta: float) -> float:
        """减少持仓（卖出时调用），返回卖出部分的成本"""
        if quantity_delta > self.quantity:
            raise ValueError(f"卖出数量({quantity_delta})超过持仓数量({self.quantity})")
        
        # 计算卖出部分的成本
        sold_cost = quantity_delta * self.avg_cost
        
        self.quantity -= quantity_delta
        self.total_cost -= sold_cost
        
        return sold_cost
