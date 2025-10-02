import sys
from PyQt5.QtWidgets import *
import pyqtgraph as pg
from api.bitcoin_api import *
from PyQt5.QtCore import QTimer
from datetime import datetime
from models.bitcoin import Bitcoin
from models.user import User
from db.db_helper import *

class DetailBitcoinWindow(QMainWindow) :
    def __init__(self, user, bitcoin, parent=None): # 클릭한 비트코인 객체 같이 가져오기
        super().__init__(parent)
        self.setWindowTitle("코인 상세 정보")
        self.db = DB(**DB_CONFIG)
        self.user = user
        self.bitcoin = bitcoin

        # 부모창 즉, bitcoin_window창을 부모로 가지고 와서 값을 자유자재로 넘겨주기 위해 선언
        self.parent_window = parent

        # 그래프
        self.data_x = []
        self.data_y = []
        self.seq = 1
        self.data_x.append(self.seq)
        self.data_y.append(bitcoin.trade_price)
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('w') 
        self.plot_widget.setLabel('left', 'Price')
        self.plot_widget.setLabel('bottom', 'Time')
        self.plot_data = self.plot_widget.plot(pen=pg.mkPen(color='k', width=1))

        central = QWidget()
        self.setCentralWidget(central)
        vbox = QVBoxLayout(central)
        detail_bit_box = QHBoxLayout()

        # 해당 비트코인 주문 정보 가져오기
        self.bitcoin_order = self.db.select_has_bitcoin(self.user, self.bitcoin)

        # 조회한 비트코인의 주문내역이 없다면 0개로 고정
        if self.bitcoin_order == None :
            self.trace_cnt = QLabel("개수 : 0")
        else :
            self.trace_cnt = QLabel(f"개수 : {str(self.bitcoin_order.trade_cnt)}")
        format_won = format(self.user.money, ",")
        self.money = QLabel(f"잔액 : {format_won}원")
        detail_bit_box.addWidget(self.trace_cnt)
        detail_bit_box.addWidget(self.money)

        self.btn_buy = QPushButton("매수")
        self.btn_sell = QPushButton("매도")
        detail_bit_box.addWidget(self.btn_buy)
        detail_bit_box.addWidget(self.btn_sell)
        vbox.addLayout(detail_bit_box)
        vbox.addWidget(self.plot_widget)
        
        self.btn_buy.clicked.connect(lambda: self.trade_bitcoin("buy"))
        self.btn_sell.clicked.connect(lambda: self.trade_bitcoin("sell"))

        self.timer = QTimer()
        self.timer.timeout.connect(lambda: self.reload_graph(bitcoin))
        self.timer.start(500)

    # 새롭게 갱신되는 비트코인 정보
    def reload_graph(self, bitcoin):
        self.seq += 1
        reload_bitcoin_info = fetch_details_bitcoin(bitcoin)

        self.data_x.append(self.seq)
        self.data_y.append(reload_bitcoin_info.trade_price)
        self.plot_data.setData(self.data_x, self.data_y)

    # 해당 창을 껐을 때, 자동으로 호출되는 close함수
    def closeEvent(self, event):
        self.timer.stop()
        event.accept()

    # 매수 / 매도
    def trade_bitcoin(self, action) :
        if action == "sell" : # 비트코인 보유 개수가 0이면 매도할게 없으니 return
            if self.bitcoin_order == None or self.bitcoin_order.trade_cnt == 0 :
                QMessageBox.warning(self, "매도 실패", "보유한 비트코인이 없습니다. 매도할 수 없습니다.")
                return
        elif action == "buy" : # 매수할 비트코인 금액보다 적은 금액을 보유중일 때, return
            if self.user.money < self.bitcoin.trade_price :
                QMessageBox.warning(self, "매수 실패", "보유 잔액이 매수할 비트코인의 금액보다 적습니다. 매수할 수 없습니다.")
                return
        trade_result = Bitcoin.trade_bitcoin(self.bitcoin, self.user, self.bitcoin_order, action)
        change_money_result = User.change_user_money(self.user, self.bitcoin, self.bitcoin_order, action)
        if trade_result == 1 and change_money_result == 1: # 주문이 잘 채결되었다면 비트코인 소유 개수 및 유저 잔액 변경
            # 해당 비트코인 주문 정보 및 잔액 리로드
            self.bitcoin_order = self.db.select_has_bitcoin(self.user, self.bitcoin)
            self.user = self.db.select_user_info(self.user.user_id)
            # 부모에서 선언한 함수 가지고 와서 user 데이터 실시간 변경
            self.parent_window.update_user_info(self.user)
            format_won = format(self.user.money, ",")
            self.money.setText(f"잔액 : {format_won}원")
            if self.bitcoin_order:
                self.trace_cnt.setText(f"개수 : {str(self.bitcoin_order.trade_cnt)}")
            else:
                self.trace_cnt.setText("개수 : 0")

