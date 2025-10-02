from db.db_helper import *

class Bitcoin :
    def __init__(self, market, korean_name, english_name):
        self.db = DB(**DB_CONFIG)

        self.market = market                # 페어코드
        self.korean_name = korean_name      # 한글명
        self.english_name = english_name    # 영문명
        
        # 동적 정보
        self.trade_price = None             # 거래가
        self.change = None                  # 가격 변동 상태
        self.signed_change_rate = None      # 전일 종가 대비 가격 변화율
        self.timestamp = None

    # 동적정보 추가 삽입
    def insert_bitcoin_details(self, trade_price, change, signed_change_rate, timestamp) :
        self.trade_price = trade_price
        self.change = change
        self.signed_change_rate = signed_change_rate
        self.timestamp = timestamp

    # 매수 / 매도
    def trade_bitcoin(self, user, order, action) :
        result = self.db.trade_bitcoin(user, self, order, action)
        return result
        

