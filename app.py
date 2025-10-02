import sys
from PyQt5.QtWidgets import QApplication
from models.bitcoin import Bitcoin
from api.bitcoin_api import *
from ui.login_dialog import LoginDialog
from ui.bitcoin_window import *

if __name__ == "__main__":
    app = QApplication(sys.argv)

    login = LoginDialog()
    # .exce_()를 실행해야 루프가 돌음
    if login.exec_() == LoginDialog.Accepted :
        logined_user_id = login.logined_user_id
        w = BitcoinWindow(logined_user_id)
        w.show()
        sys.exit(app.exec_())
    else:
        sys.exit(0)