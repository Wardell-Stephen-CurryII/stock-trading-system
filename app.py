"""
小嗨的金库系统 - Flask主程序入口
"""
from flask import Flask, render_template, jsonify, request
from config import Config, DATA_DIR
import os

# 创建Flask应用
app = Flask(__name__)
app.config.from_object(Config)

# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)

# 导入服务
from services.portfolio_service import PortfolioService
from services.transaction_service import TransactionService
from services.market_service import MarketService

# 初始化服务
portfolio_service = PortfolioService()
transaction_service = TransactionService()
market_service = MarketService()


# ============ 页面路由 ============

@app.route('/')
def dashboard():
    """仪表盘首页"""
    return render_template('dashboard.html')


@app.route('/portfolio')
def portfolio():
    """持仓列表页"""
    return render_template('portfolio.html')


@app.route('/trade')
def trade():
    """交易页面"""
    return render_template('trade.html')


@app.route('/transactions')
def transactions():
    """交易记录页"""
    return render_template('transactions.html')


@app.route('/analysis')
def analysis():
    """收益分析页"""
    return render_template('analysis.html')


# ============ API路由 ============

@app.route('/api/portfolio', methods=['GET'])
def api_get_portfolio():
    """获取持仓数据"""
    try:
        portfolio_data = portfolio_service.get_portfolio_with_prices()
        return jsonify({'success': True, 'data': portfolio_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/portfolio/refresh', methods=['POST'])
def api_refresh_portfolio():
    """刷新持仓价格"""
    try:
        portfolio_data = portfolio_service.refresh_prices()
        return jsonify({'success': True, 'data': portfolio_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/portfolio/update_price', methods=['POST'])
def api_update_asset_price():
    """更新持仓的当前价格（用户手动修改）"""
    try:
        data = request.get_json()
        code = data.get('code')
        price = data.get('price')
        
        if not code or price is None:
            return jsonify({'success': False, 'error': '缺少必要参数'}), 400
        
        portfolio_data = portfolio_service.update_asset_price(code, float(price))
        if portfolio_data is None:
            return jsonify({'success': False, 'error': '资产不存在'}), 404
        
        return jsonify({'success': True, 'data': portfolio_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/portfolio/summary', methods=['GET'])
def api_get_portfolio_summary():
    """获取持仓汇总数据"""
    try:
        summary = portfolio_service.get_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trade/buy', methods=['POST'])
def api_buy():
    """买入操作"""
    try:
        data = request.get_json()
        result = transaction_service.buy(
            code=data['code'],
            name=data['name'],
            asset_type=data['asset_type'],
            quantity=float(data['quantity']),
            price=float(data['price']),
            date=data.get('date'),
            fee=float(data.get('fee', 0)),
            note=data.get('note', '')
        )
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trade/sell', methods=['POST'])
def api_sell():
    """卖出操作"""
    try:
        data = request.get_json()
        result = transaction_service.sell(
            code=data['code'],
            quantity=float(data['quantity']),
            price=float(data['price']),
            date=data.get('date'),
            fee=float(data.get('fee', 0)),
            note=data.get('note', '')
        )
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/transactions', methods=['GET'])
def api_get_transactions():
    """获取交易记录"""
    try:
        asset_code = request.args.get('code')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        transactions = transaction_service.get_transactions(
            asset_code=asset_code,
            start_date=start_date,
            end_date=end_date
        )
        return jsonify({'success': True, 'data': transactions})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/transactions/<transaction_id>', methods=['DELETE'])
def api_delete_transaction(transaction_id):
    """删除交易记录"""
    try:
        result = transaction_service.delete_transaction(transaction_id)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/market/quote/<code>', methods=['GET'])
def api_get_quote(code):
    """获取实时行情"""
    try:
        asset_type = request.args.get('type', 'stock')
        quote = market_service.get_quote(code, asset_type)
        return jsonify({'success': True, 'data': quote})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/market/search/<keyword>', methods=['GET'])
def api_search_asset(keyword):
    """搜索股票/基金"""
    try:
        asset_type = request.args.get('type', 'stock')
        results = market_service.search(keyword, asset_type)
        return jsonify({'success': True, 'data': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/analysis/profit', methods=['GET'])
def api_get_profit_analysis():
    """获取收益分析数据"""
    try:
        period = request.args.get('period', 'daily')
        analysis = portfolio_service.get_profit_analysis(period)
        return jsonify({'success': True, 'data': analysis})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
