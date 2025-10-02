from PyQt5.QtWidgets import *
from db.db_helper import DB, DB_CONFIG
from api.bitcoin_api import *
from ui.detail_bitcoin_window import *
from models.bitcoin import *
from models.user import *
from ui.has_bitcoin_window import HasBitcoinWindow

class BitcoinWindow(QMainWindow):
    def __init__(self, logined_user_id):
        super().__init__()
        self.setWindowTitle("비트코인 리스트")
        self.db = DB(**DB_CONFIG)

        self.logined_user_id = logined_user_id

        self.user = self.db.select_user_info(self.logined_user_id)

        central = QWidget()
        self.setCentralWidget(central)
        bit_box = QVBoxLayout(central)

        # 상단 : 로그인 정보
        form_box = QHBoxLayout()
        
        self.user_nm = QLabel(f"이름 : {self.user.user_nm}")
        self.my_bitcoin = QPushButton("보유코인")
        self.my_bitcoin.clicked.connect(self.move_has_bitcoin_window)
        form_box.addWidget(self.user_nm)
        form_box.addWidget(self.my_bitcoin)


        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["페어코드", "한글명", "영문명"])
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)

        # 배치
        bit_box.addLayout(form_box)
        bit_box.addWidget(self.table)

        # 초기 데이터 로드
        self.bitcoin_list = fetch_bitcoin_list()
        self.load_bitcoin_list(self.bitcoin_list)
        self.table.resizeColumnsToContents()

        # 창 크기
        table_width = self.table.verticalHeader().width() + sum(
            [self.table.columnWidth(i) for i in range(self.table.columnCount())]
        )

        extra_width = 40  
        self.resize(table_width + extra_width, self.height())


        
    def load_bitcoin_list(self, bitcoin_list) :
        self.table.setRowCount(len(bitcoin_list))

        for row, bitcoin in enumerate(bitcoin_list):
            self.table.setItem(row, 0, QTableWidgetItem(bitcoin.market))
            self.table.setItem(row, 1, QTableWidgetItem(bitcoin.korean_name))
            self.table.setItem(row, 2, QTableWidgetItem(bitcoin.english_name))

        self.table.cellClicked.connect(self.click_detail_bitcoin)

    # row 클릭 이벤트
    def click_detail_bitcoin(self, row, column) :
        # bitcoin_api.py 내 fetch_details_bitcoin 함수를 이용하여 market key값을 통해 details가 추가된 정보 넘기기
        self.detail_window = DetailBitcoinWindow(self.user, fetch_details_bitcoin(self.bitcoin_list[row]), parent=self)
        self.detail_window.show()
    
    # 보유코인 페이지로 이동
    def move_has_bitcoin_window(self) :
        self.has_bitcoin_window = HasBitcoinWindow(self.user)
        self.has_bitcoin_window.show()


    def update_user_info(self, updated_user) :
        self.user = updated_user