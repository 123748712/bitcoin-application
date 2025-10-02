import pymysql


DB_CONFIG = dict(
    host="localhost",
    user="root",
    password="1234",
    database="example",
    charset="utf8"
)

class DB:
    def __init__(self, **config):
        self.config = config

    def connect(self):
        return pymysql.connect(**self.config)

    # 로그인 검증
    def verify_user(self, user_id, user_pw):
        sql = "SELECT COUNT(*) FROM BTC_USERS WHERE USER_ID=%s AND USER_PW=%s"
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (user_id, user_pw))
                count = cur.fetchone()
                return count[0] == 1
            
    # 현재 로그인한 아이디 정보 조회
    def select_user_info(self, user_id) :
        from models.user import User
        sql = "SELECT USER_ID, USER_PW, USER_NM, MONEY FROM BTC_USERS WHERE USER_ID = %s"
        with self.connect() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(sql, (user_id,))
                user = cur.fetchone()
                if user == None :
                    return None
                else :
                    return User(user["USER_ID"], user["USER_PW"], user["USER_NM"], user["MONEY"])


    # 보유 비트코인 단일 조회
    def select_has_bitcoin(self, user, bitcoin) :
        from models.order import Order
        sql = "SELECT USER_ID, MARKET, TRADE_PRICE, TRADE_TIMESTAMP, TRADE_CNT FROM BTC_ORDERS WHERE USER_ID = %s AND MARKET = %s"
        with self.connect() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(sql, (user.user_id, bitcoin.market))
                order = cur.fetchone()
                if order == None :
                    return None
                else :
                    return Order(order["USER_ID"], order["MARKET"], order["TRADE_PRICE"], order["TRADE_TIMESTAMP"], order["TRADE_CNT"])

    # 비트코인 매수 / 매도
    def trade_bitcoin(self, user, bitcoin, order, action):
        if action == "buy" : # 매수
            # 전달받은 주문내역이 없다면
            if order == None :
                sql = """
                    INSERT INTO BTC_ORDERS (USER_ID, MARKET, TRADE_PRICE, TRADE_TIMESTAMP, TRADE_CNT)
                    VALUES (%s, %s, %s, NOW(), 1)
                """
                with self.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(sql, (user.user_id, bitcoin.market, bitcoin.trade_price))
                        count = cur.rowcount
                        if count == 1 :
                            conn.commit()
                        else :
                            conn.rollback()
                return count == 1
            else : # 있다면 개수는 기존개수 + 1 구매 금액 : 거래금액 + 현재금액
                sql = """
                    UPDATE BTC_ORDERS T1
                    JOIN (
                        SELECT USER_ID, MARKET, TRADE_CNT, TRADE_PRICE
                        FROM BTC_ORDERS
                        WHERE USER_ID = %s AND MARKET = %s
                    ) T2 ON T1.USER_ID = T2.USER_ID AND T1.MARKET = T2.MARKET
                    SET T1.TRADE_CNT = T2.TRADE_CNT + 1
                        , T1.TRADE_PRICE = T2.TRADE_PRICE + %s
                """
                with self.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(sql, (user.user_id, bitcoin.market, bitcoin.trade_price))
                        count = cur.rowcount
                        if count == 1 :
                            conn.commit()
                        else :
                            conn.rollback()
                return count == 1
        elif action == "sell" : # 매도
            # 현재 매도할 주문 정보 조회 (주문이 1개 이하라면 delete작업을 진행해야하기 때문)
            has_order = self.select_has_bitcoin(user, bitcoin)

            if has_order.trade_cnt == 1 :
                sql = """
                    DELETE FROM BTC_ORDERS
                    WHERE USER_ID = %s
                    AND MARKET = %s
                """
                with self.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(sql, (user.user_id, bitcoin.market,))
                        count = cur.rowcount
                        if count == 1 :
                            conn.commit()
                        else :
                            conn.rollback()
                return count == 1
            else :
                sql = """
                    UPDATE BTC_ORDERS T1
                    JOIN (
                        SELECT USER_ID, MARKET, TRADE_CNT, TRADE_PRICE
                        FROM BTC_ORDERS
                        WHERE USER_ID = %s AND MARKET = %s
                    ) T2 ON T1.USER_ID = T2.USER_ID AND T1.MARKET = T2.MARKET
                    SET T1.TRADE_CNT = T2.TRADE_CNT - 1
                        , T1.TRADE_PRICE = T2.TRADE_PRICE - %s
                """
                with self.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(sql, (user.user_id, bitcoin.market, order.trade_price))
                        count = cur.rowcount
                        if count == 1 :
                            conn.commit()
                        else :
                            conn.rollback()
                return count == 1
            
        
    # 잔액변동
    def change_user_money(self, user, bitcoin, order, action) :
        if action == "buy" :
             sql = """
                UPDATE BTC_USERS T1
                JOIN ( 
                    SELECT USER_ID, MONEY
                    FROM BTC_USERS
                    WHERE USER_ID = %s
                ) T2 ON T1.USER_ID = T2.USER_ID
                SET T1.MONEY = T1.MONEY - %s
            """
        elif action == "sell" :
             sql = """
                UPDATE BTC_USERS T1
                JOIN ( 
                    SELECT USER_ID, MONEY
                    FROM BTC_USERS
                    WHERE USER_ID = %s
                ) T2 ON T1.USER_ID = T2.USER_ID
                SET T1.MONEY = T1.MONEY + %s
            """
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (user.user_id, bitcoin.trade_price))
                count = cur.rowcount
                if count == 1 :
                    conn.commit()
                else :
                    conn.rollback()
        return count == 1
       
    # 보유 비트코인 리스트 조회
    def select_has_bitcoin_list(self, user) :
        from models.order import Order
        sql = "SELECT USER_ID, MARKET, TRADE_PRICE, TRADE_TIMESTAMP, TRADE_CNT FROM BTC_ORDERS WHERE USER_ID = %s"
        with self.connect() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(sql, (user.user_id))
                rows = cur.fetchall()
                if rows == None :
                    return None
                else :
                    return [Order(row["USER_ID"], row["MARKET"], row["TRADE_PRICE"], row["TRADE_TIMESTAMP"], row["TRADE_CNT"]) for row in rows]
    

    def sign_up(self, user) :
        sql = """
            INSERT INTO BTC_USERS (USER_ID, USER_PW, USER_NM, MONEY)
            VALUES (%s, %s, %s, %s)
        """
        with self.connect() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(sql, (user.user_id, user.user_pw, user.user_nm, user.money))
                count = cur.rowcount
                if count == 1 :
                    conn.commit()
                else :
                    conn.rollback()
        return count == 1
