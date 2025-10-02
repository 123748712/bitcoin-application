from db.db_helper import *
from models.bitcoin import Bitcoin

class User:
    def __init__(self, user_id, user_pw, user_nm, money):
        self.db = DB(**DB_CONFIG)
        self.user_id = user_id
        self.user_pw = user_pw
        self.user_nm = user_nm
        self.money = money
    
    # 매수를 통한 잔액 감소 함수
    def change_user_money(self, bitcoin, order, action) :
        result = self.db.change_user_money(self, bitcoin, order, action)
        return result