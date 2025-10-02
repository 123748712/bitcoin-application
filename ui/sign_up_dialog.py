import sys
from PyQt5.QtWidgets import *
from api.bitcoin_api import *
from PyQt5.QtCore import QTimer
from datetime import datetime
from models.bitcoin import Bitcoin
from models.user import User
from db.db_helper import *

class SignUpDialog(QDialog) :
    def __init__(self, parent=None) :
        super().__init__(parent)
        self.setWindowTitle("회원가입")
        self.db = DB(**DB_CONFIG)

        self.user_nm = QLineEdit()
        self.user_id = QLineEdit()
        self.user_pw = QLineEdit()
        self.user_pw_chk = QLineEdit()
        
        self.user_pw.setEchoMode(QLineEdit.Password)
        self.user_pw_chk.setEchoMode(QLineEdit.Password)

        form = QFormLayout()
        form.addRow("이름", self.user_nm)
        form.addRow("아이디", self.user_id)
        form.addRow("비밀번호", self.user_pw)
        form.addRow("아이디", self.user_pw_chk)

        self.btn_sign_up = QPushButton("회원가입")
        self.btn_sign_up.clicked.connect(self.sign_up)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(self.btn_sign_up)
        self.setLayout(layout)

    def sign_up(self) :
        user_nm = self.user_nm.text().strip()
        user_id = self.user_id.text().strip()
        user_pw = self.user_pw.text().strip()
        user_pw_chk = self.user_pw_chk.text().strip()

        if not self.is_filled(user_nm, user_id, user_pw, user_pw_chk) : # 한개라도 작성하지 않았다면
            QMessageBox.critical(self, "실패", "입력 값이 부족합니다.")
            return
        else :
            if user_pw != user_pw_chk : # 비밀번호와 비밀번호 확인이 다르다면
                QMessageBox.critical(self, "실패", "비밀번호를 잘못입력하셨습니다.")
                return
            else :
                user_chk = self.db.select_user_info(user_id)
                if user_chk != None : # 아이디가 존재한다면 (회원정보가 조회된다면)
                    QMessageBox.critical(self, "실패", "존재하는 아이디입니다.")
                else :
                    user = User(user_nm, user_id, user_pw, 100000)
                    self.db.sign_up(user)
                    QMessageBox.critical(self, "성공", "가입 완료되었습니다.")
                    self.accept()
    def is_filled(self, *args):
        return all(arg.strip() for arg in args)


    