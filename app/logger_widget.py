from PyQt5.QtWidgets import QTextEdit
import logging

class QTextEditLogger(logging.Handler):
    def __init__(self, widget: QTextEdit):
        super().__init__()
        self.widget = widget

    def emit(self, record):
        try:
            msg = self.format(record)
            self.widget.append(msg)
        except Exception:
            pass
