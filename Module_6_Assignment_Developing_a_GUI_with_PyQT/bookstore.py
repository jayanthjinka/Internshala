import sys
import os
import sqlite3
from PyQt5 import QtWidgets, QtCore
from PyQt5.QtGui import QIntValidator


class BookStoreWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.centralwidget = QtWidgets.QWidget()
        self.setCentralWidget(self.centralwidget)

        self.mainLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.mainLayout.setContentsMargins(28, 28, 28, 28)

        self.priceLayout = QtWidgets.QGridLayout()
        self.mainLayout.addLayout(self.priceLayout)

        self.bookTitleLabel = QtWidgets.QLabel("Book Title:")
        self.bookTitleLineEdit = QtWidgets.QLineEdit()
        self.findPriceButton = QtWidgets.QPushButton("Find Price")
        self.priceLabel = QtWidgets.QLabel("Price:")
        self.priceValueLabel = QtWidgets.QLabel("Rs. 0")

        self.priceLayout.addWidget(self.bookTitleLabel, 0, 0)
        self.priceLayout.addWidget(self.bookTitleLineEdit, 0, 1)
        self.priceLayout.addWidget(self.findPriceButton, 0, 2)
        self.priceLayout.addWidget(self.priceLabel, 1, 0)
        self.priceLayout.addWidget(self.priceValueLabel, 1, 1, 1, 2)

        self.separatorLine = QtWidgets.QFrame()
        self.separatorLine.setFrameShape(QtWidgets.QFrame.HLine)
        self.separatorLine.setFrameShadow(QtWidgets.QFrame.Sunken)
        self.mainLayout.addWidget(self.separatorLine)

        self.totalLayout = QtWidgets.QGridLayout()
        self.mainLayout.addLayout(self.totalLayout)

        self.quantityLabel = QtWidgets.QLabel("Quantity:")
        self.quantityLineEdit = QtWidgets.QLineEdit()
        self.findTotalButton = QtWidgets.QPushButton("Find Total")
        self.totalLabel = QtWidgets.QLabel("Total:")
        self.totalValueLabel = QtWidgets.QLabel("Rs. 0")

        self.totalLayout.addWidget(self.quantityLabel, 0, 0)
        self.totalLayout.addWidget(self.quantityLineEdit, 0, 1)
        self.totalLayout.addWidget(self.findTotalButton, 0, 2)
        self.totalLayout.addWidget(self.totalLabel, 1, 0)
        self.totalLayout.addWidget(self.totalValueLabel, 1, 1, 1, 2)

        self.spacerItem = QtWidgets.QSpacerItem(
            20,
            40,
            QtWidgets.QSizePolicy.Minimum,
            QtWidgets.QSizePolicy.Expanding
        )
        self.mainLayout.addItem(self.spacerItem)

        self.setWindowTitle("Book Store")

        self.database_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "bookstore.db"
        )

        self.price = 0
        self.quantityLineEdit.setValidator(QIntValidator())

        self.findPriceButton.clicked.connect(self.find_price)
        self.findTotalButton.clicked.connect(self.find_total)

    def find_price(self):
        title = self.bookTitleLineEdit.text()

        connection = sqlite3.connect(self.database_path)
        cursor = connection.cursor()

        cursor.execute(
            "SELECT price FROM books WHERE title = ?",
            (title,)
        )

        result = cursor.fetchone()
        connection.close()

        if result is None:
            self.price = 0
            self.priceValueLabel.setText("Rs. 0")

            QtWidgets.QMessageBox.warning(
                self,
                "Book not found",
                "Book is not found."
            )
        else:
            self.price = result[0]
            self.priceValueLabel.setText(f"Rs. {self.price:.2f}")

    def find_total(self):
        quantity = int(self.quantityLineEdit.text())
        total = self.price * quantity
        self.totalValueLabel.setText(f"Rs. {total:.2f}")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = BookStoreWindow()
    window.show()
    sys.exit(app.exec_())
