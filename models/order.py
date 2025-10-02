from models.bitcoin import Bitcoin
class Order :
    def __init__(self, user_id, market, trade_price, trade_timestamp, trade_cnt, bitcoin=None):
        self.user_id = user_id
        self.market = market
        self.trade_price = trade_price
        self.trade_timestamp = trade_timestamp
        self.trade_cnt = trade_cnt
        self.bitcoin = bitcoin # 유동적으로 포함시킬 수 있도록


    
        
        