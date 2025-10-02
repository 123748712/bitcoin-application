from PyQt5.QtWidgets import *
from db.db_helper import DB, DB_CONFIG
from api.bitcoin_api import *
from ui.detail_bitcoin_window import *
from models.bitcoin import *
from models.user import *

# 마이페이지 비트코인 조회
class HasBitcoinWindow(QMainWindow) :
    def __init__(self, user) :
        super().__init__()
        self.setWindowTitle("보유 비트코인 정보")
        self.db = DB(**DB_CONFIG)

        self.user = user

        central = QWidget()
        self.setCentralWidget(central)
        vbox = QVBoxLayout(central)
        has_bit_box = QHBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["페어코드", "한글명", "보유 개수", "구매 금액", "변화율"])
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)

        vbox.addLayout(has_bit_box)
        has_bit_box.addWidget(self.table)

        self.timer = QTimer()
        self.timer.timeout.connect(lambda: self.get_has_bitcoin())
        self.timer.start(500)
        
        

        # 창 크기
        table_width = self.table.verticalHeader().width() + sum(
            [self.table.columnWidth(i) for i in range(self.table.columnCount())]
        )

        self.resize(table_width, self.height())


    # 보유 코인 주문 리스트 조회
    def get_has_bitcoin(self) :
        # 모든 코인 목록
        all_btc_list = fetch_bitcoin_list()
        # key : value = market : korean_name
        btc_dict = {btc.market : btc.korean_name for btc in all_btc_list}

        # 현재 보유 코인
        orders = self.db.select_has_bitcoin_list(self.user)
        # 보유코인 딕셔너리화
        order_dict = {order.market : order for order in orders}

        # 보유 페어코드 ","로 묶기
        markets = []
        for order in orders :
            markets.append(order.market)

        markets = ",".join(markets)

        # 내가 보유한 코인 상세정보 리스트
        has_btc_details_list = fetch_has_details_bitcoin(markets)

        # korean_name과 order 정보 매핑
        for btc in has_btc_details_list :
            btc.korean_name = btc_dict.get(btc.market)
            btc.order = order_dict.get(btc.market)

        # 보유코인 테이블 생성
        self.table.setRowCount(len(has_btc_details_list))

        for row, bitcoin in enumerate(has_btc_details_list):   
            # ((현재 시세 × 총 구매 개수 - 총 구매 금액) / 총 구매 금액) × 100
            rate = ((int(bitcoin.trade_price) * int(bitcoin.order.trade_cnt) - int(bitcoin.order.trade_price)) / int(bitcoin.order.trade_price)) * 100
            rate = round(rate, 5) # 소수점 2자리 반올림
            format_won = format(bitcoin.order.trade_price, ",")
            self.table.setItem(row, 0, QTableWidgetItem(bitcoin.market))
            self.table.setItem(row, 1, QTableWidgetItem(bitcoin.korean_name))
            self.table.setItem(row, 2, QTableWidgetItem(str(format_won)))
            self.table.setItem(row, 3, QTableWidgetItem(str(bitcoin.order.trade_cnt)))
            self.table.setItem(row, 4, QTableWidgetItem(str(rate) + "%"))

        self.table.resizeColumnsToContents()

    def closeEvent(self, event):
        self.timer.stop()
        event.accept()
