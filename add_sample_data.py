#!/usr/bin/env python3
"""
添加示例数据到投资管理系统
"""
import json
import os
from datetime import datetime, timedelta

# 数据文件路径
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
PORTFOLIO_FILE = os.path.join(DATA_DIR, 'portfolio.json')
TRANSACTIONS_FILE = os.path.join(DATA_DIR, 'transactions.json')

def add_sample_data():
    """添加示例数据"""
    
    # 示例持仓数据
    sample_portfolio = {
        "assets": [
            {
                "id": "1",
                "code": "600519",
                "name": "贵州茅台",
                "asset_type": "stock",
                "quantity": 100,
                "avg_cost": 1500.00,
                "total_cost": 150000.00,
                "created_at": "2024-01-15"
            },
            {
                "id": "2",
                "code": "000858",
                "name": "五粮液",
                "asset_type": "stock",
                "quantity": 200,
                "avg_cost": 120.50,
                "total_cost": 24100.00,
                "created_at": "2024-02-20"
            },
            {
                "id": "3",
                "code": "510300",
                "name": "沪深300ETF",
                "asset_type": "etf",
                "quantity": 500,
                "avg_cost": 3.80,
                "total_cost": 1900.00,
                "created_at": "2024-03-10"
            },
            {
                "id": "4",
                "code": "000001",
                "name": "华夏成长混合",
                "asset_type": "fund",
                "quantity": 1000,
                "avg_cost": 1.25,
                "total_cost": 1250.00,
                "created_at": "2024-04-05"
            }
        ]
    }
    
    # 示例交易记录
    sample_transactions = {
        "transactions": [
            {
                "id": "1",
                "asset_code": "600519",
                "asset_name": "贵州茅台",
                "asset_type": "stock",
                "action": "buy",
                "quantity": 100,
                "price": 1500.00,
                "amount": 150000.00,
                "fee": 15.00,
                "date": "2024-01-15",
                "note": "长期持有",
                "created_at": "2024-01-15T10:30:00"
            },
            {
                "id": "2",
                "asset_code": "000858",
                "asset_name": "五粮液",
                "asset_type": "stock",
                "action": "buy",
                "quantity": 200,
                "price": 120.50,
                "amount": 24100.00,
                "fee": 10.00,
                "date": "2024-02-20",
                "note": "白酒板块配置",
                "created_at": "2024-02-20T14:20:00"
            },
            {
                "id": "3",
                "asset_code": "510300",
                "asset_name": "沪深300ETF",
                "asset_type": "etf",
                "action": "buy",
                "quantity": 500,
                "price": 3.80,
                "amount": 1900.00,
                "fee": 1.00,
                "date": "2024-03-10",
                "note": "指数基金定投",
                "created_at": "2024-03-10T09:15:00"
            },
            {
                "id": "4",
                "asset_code": "000001",
                "asset_name": "华夏成长混合",
                "asset_type": "fund",
                "action": "buy",
                "quantity": 1000,
                "price": 1.25,
                "amount": 1250.00,
                "fee": 0,
                "date": "2024-04-05",
                "note": "场外基金申购",
                "created_at": "2024-04-05T13:45:00"
            },
            {
                "id": "5",
                "asset_code": "600036",
                "asset_name": "招商银行",
                "asset_type": "stock",
                "action": "buy",
                "quantity": 300,
                "price": 28.50,
                "amount": 8550.00,
                "fee": 8.55,
                "date": "2024-05-12",
                "note": "银行股配置",
                "created_at": "2024-05-12T11:10:00"
            },
            {
                "id": "6",
                "asset_code": "600036",
                "asset_name": "招商银行",
                "asset_type": "stock",
                "action": "sell",
                "quantity": 150,
                "price": 32.00,
                "amount": 4800.00,
                "fee": 4.80,
                "date": "2024-06-18",
                "note": "部分止盈",
                "created_at": "2024-06-18T15:30:00",
                "realized_profit": 480.00
            }
        ]
    }
    
    # 确保数据目录存在
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # 写入持仓数据
    with open(PORTFOLIO_FILE, 'w', encoding='utf-8') as f:
        json.dump(sample_portfolio, f, ensure_ascii=False, indent=2)
    
    # 写入交易记录
    with open(TRANSACTIONS_FILE, 'w', encoding='utf-8') as f:
        json.dump(sample_transactions, f, ensure_ascii=False, indent=2)
    
    print("示例数据添加成功！")
    print(f"持仓文件: {PORTFOLIO_FILE}")
    print(f"交易记录文件: {TRANSACTIONS_FILE}")
    print("\n添加的持仓:")
    for asset in sample_portfolio['assets']:
        print(f"  - {asset['code']} {asset['name']}: {asset['quantity']}股/份")
    
    print("\n添加的交易记录:")
    for tx in sample_transactions['transactions']:
        action = "买入" if tx['action'] == 'buy' else "卖出"
        print(f"  - {tx['date']} {action} {tx['asset_code']} {tx['asset_name']}: {tx['quantity']}股/份")

if __name__ == '__main__':
    add_sample_data()