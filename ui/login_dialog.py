from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QMessageBox
from db.db_helper import DB, DB_CONFIG
from ui.sign_up_dialog import SignUpDialog

class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("로그인")
        self.db = DB(**DB_CONFIG)

        self.user_id = QLineEdit()
        self.user_pw = QLineEdit()
        self.user_pw.setEchoMode(QLineEdit.Password)

        form = QFormLayout()
        form.addRow("아이디", self.user_id)
        form.addRow("비밀번호", self.user_pw)

        self.btn_login = QPushButton("로그인")
        self.btn_login.clicked.connect(self.try_login)

        self.btn_sign_up = QPushButton("회원가입")
        self.btn_sign_up.clicked.connect(self.sign_up)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(self.btn_login)
        layout.addWidget(self.btn_sign_up)
        self.setLayout(layout)

    def try_login(self):
        uid = self.user_id.text().strip()
        pw = self.user_pw.text().strip()
        if not uid or not pw:
            QMessageBox.warning(self, "오류", "아이디와 비밀번호를 모두 입력하세요.")
            return

        ok = self.db.verify_user(uid, pw)
        if ok:
            self.logined_user_id = uid
            self.accept()
        else:
            QMessageBox.critical(self, "실패", "아이디 또는 비밀번호가 올바르지 않습니다.")


    def sign_up(self) :
        sign = SignUpDialog()
        sign.exec_()
