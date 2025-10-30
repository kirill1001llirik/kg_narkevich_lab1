import sys
import colorsys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QGroupBox, QGridLayout,
    QLabel, QSlider, QLineEdit, QPushButton, QFrame, QColorDialog
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette


class ColorPickerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Color Picker на PySide6")
        self.setGeometry(100, 100, 500, 600)

        # Флаг для предотвращения рекурсивных обновлений
        self._updating = False

        # Основной макет
        main_layout = QVBoxLayout(self)

        # --- Панель отображения цвета ---
        self.color_display = QFrame()
        self.color_display.setFrameShape(QFrame.StyledPanel)
        self.color_display.setAutoFillBackground(True)
        self.set_frame_color(QColor("black"))  # Начальный цвет
        self.color_display.setMinimumHeight(100)
        main_layout.addWidget(self.color_display)

        # --- Группа RGB ---
        rgb_group = QGroupBox("RGB")
        rgb_layout = QGridLayout()
        self.r_slider, self.r_edit = self._create_slider_group(0, 255, self.update_from_rgb)
        self.g_slider, self.g_edit = self._create_slider_group(0, 255, self.update_from_rgb)
        self.b_slider, self.b_edit = self._create_slider_group(0, 255, self.update_from_rgb)
        rgb_layout.addWidget(QLabel("R:"), 0, 0)
        rgb_layout.addWidget(self.r_slider, 0, 1)
        rgb_layout.addWidget(self.r_edit, 0, 2)
        rgb_layout.addWidget(QLabel("G:"), 1, 0)
        rgb_layout.addWidget(self.g_slider, 1, 1)
        rgb_layout.addWidget(self.g_edit, 1, 2)
        rgb_layout.addWidget(QLabel("B:"), 2, 0)
        rgb_layout.addWidget(self.b_slider, 2, 1)
        rgb_layout.addWidget(self.b_edit, 2, 2)
        rgb_group.setLayout(rgb_layout)
        main_layout.addWidget(rgb_group)

        # --- Группа CMYK ---
        cmyk_group = QGroupBox("CMYK")
        cmyk_layout = QGridLayout()
        self.c_slider, self.c_edit = self._create_slider_group(0, 100, self.update_from_cmyk)
        self.m_slider, self.m_edit = self._create_slider_group(0, 100, self.update_from_cmyk)
        self.y_slider, self.y_edit = self._create_slider_group(0, 100, self.update_from_cmyk)
        self.k_slider, self.k_edit = self._create_slider_group(0, 100, self.update_from_cmyk)
        cmyk_layout.addWidget(QLabel("C:"), 0, 0)
        cmyk_layout.addWidget(self.c_slider, 0, 1)
        cmyk_layout.addWidget(self.c_edit, 0, 2)
        cmyk_layout.addWidget(QLabel("M:"), 1, 0)
        cmyk_layout.addWidget(self.m_slider, 1, 1)
        cmyk_layout.addWidget(self.m_edit, 1, 2)
        cmyk_layout.addWidget(QLabel("Y:"), 2, 0)
        cmyk_layout.addWidget(self.y_slider, 2, 1)
        cmyk_layout.addWidget(self.y_edit, 2, 2)
        cmyk_layout.addWidget(QLabel("K:"), 3, 0)
        cmyk_layout.addWidget(self.k_slider, 3, 1)
        cmyk_layout.addWidget(self.k_edit, 3, 2)
        cmyk_group.setLayout(cmyk_layout)
        main_layout.addWidget(cmyk_group)

        # --- Группа HLS ---
        hls_group = QGroupBox("HLS")
        hls_layout = QGridLayout()
        self.h_slider, self.h_edit = self._create_slider_group(0, 360, self.update_from_hls)
        self.l_slider, self.l_edit = self._create_slider_group(0, 100, self.update_from_hls)
        self.s_slider, self.s_edit = self._create_slider_group(0, 100, self.update_from_hls)
        hls_layout.addWidget(QLabel("H:"), 0, 0)
        hls_layout.addWidget(self.h_slider, 0, 1)
        hls_layout.addWidget(self.h_edit, 0, 2)
        hls_layout.addWidget(QLabel("L:"), 1, 0)
        hls_layout.addWidget(self.l_slider, 1, 1)
        hls_layout.addWidget(self.l_edit, 1, 2)
        hls_layout.addWidget(QLabel("S:"), 2, 0)
        hls_layout.addWidget(self.s_slider, 2, 1)
        hls_layout.addWidget(self.s_edit, 2, 2)
        hls_group.setLayout(hls_layout)
        main_layout.addWidget(hls_group)

        # --- Кнопка выбора цвета ---
        self.color_dialog_button = QPushButton("Выбрать цвет из палитры")
        self.color_dialog_button.clicked.connect(self.choose_color)
        main_layout.addWidget(self.color_dialog_button)

        # Инициализация начальных значений
        self.update_from_rgb()

    def _create_slider_group(self, min_val, max_val, update_func):
        """Вспомогательная функция для создания слайдера и поля ввода."""
        slider = QSlider(Qt.Horizontal)
        slider.setRange(min_val, max_val)

        edit = QLineEdit("0")
        edit.setFixedWidth(40)

        slider.valueChanged.connect(lambda val: edit.setText(str(val)))
        slider.valueChanged.connect(lambda: update_func())
        edit.editingFinished.connect(lambda: slider.setValue(int(float(edit.text()))))

        return slider, edit

    # --- Функции конвертации ---
    def rgb_to_cmyk(self, r, g, b):
        r_ = r / 255.0
        g_ = g / 255.0
        b_ = b / 255.0
        k = 1 - max(r_, g_, b_)
        if k == 1:
            return 0, 0, 0, 100
        c = (1 - r_ - k) / (1 - k)
        m = (1 - g_ - k) / (1 - k)
        y = (1 - b_ - k) / (1 - k)
        return c * 100, m * 100, y * 100, k * 100

    def cmyk_to_rgb(self, c, m, y, k):
        r = 255 * (1 - c / 100.0) * (1 - k / 100.0)
        g = 255 * (1 - m / 100.0) * (1 - k / 100.0)
        b = 255 * (1 - y / 100.0) * (1 - k / 100.0)
        return r, g, b
    '''
    def rgb_to_hls(self, r, g, b):
        h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
        return h * 360, l * 100, s * 100

    def hls_to_rgb(self, h, l, s):
        r, g, b = colorsys.hls_to_rgb(h / 360.0, l / 100.0, s / 100.0)
        return r * 255, g * 255, b * 255
    '''
    def rgb_to_hls(self, r, g, b):
        r /= 255.0
        g /= 255.0
        b /= 255.0

        max_c = max(r, g, b)
        min_c = min(r, g, b)

        l = (max_c + min_c) / 2.0

        if max_c == min_c:
            h = 0.0
            s = 0.0
        else:
            if l < 0.5:
                s = (max_c - min_c) / (max_c + min_c)
            else:
                s = (max_c - min_c) / (2.0 - max_c - min_c)
            delta = max_c - min_c
            if max_c == r:
                h = (g - b) / delta
            elif max_c == g:
                h = 2.0 + (b - r) / delta
            else:  # max_c == b
                h = 4.0 + (r - g) / delta
            h *= 60
            if h < 0:
                h += 360
        return h, l * 100, s * 100

    def hls_to_rgb(self, h, l, s):
        h /= 360.0
        l /= 100.0
        s /= 100.0
        if s == 0:
            r = g = b = l
        else:
            def hue_to_rgb_component(p, q, t):
                if t < 0: t += 1
                if t > 1: t -= 1
                if t < 1 / 6: return p + (q - p) * 6 * t
                if t < 1 / 2: return q
                if t < 2 / 3: return p + (q - p) * (2 / 3 - t) * 6
                return p
            if l < 0.5:
                q = l * (1 + s)
            else:
                q = l + s - l * s
            p = 2 * l - q
            r = hue_to_rgb_component(p, q, h + 1 / 3)
            g = hue_to_rgb_component(p, q, h)
            b = hue_to_rgb_component(p, q, h - 1 / 3)
        return r * 255, g * 255, b * 255


    # --- Функции обновления ---
    def update_from_rgb(self):
        if self._updating: return
        self._updating = True

        r, g, b = self.r_slider.value(), self.g_slider.value(), self.b_slider.value()

        c, m, y, k = self.rgb_to_cmyk(r, g, b)
        self.c_slider.setValue(int(c));
        self.m_slider.setValue(int(m));
        self.y_slider.setValue(int(y));
        self.k_slider.setValue(int(k))

        h, l, s = self.rgb_to_hls(r, g, b)
        self.h_slider.setValue(int(h));
        self.l_slider.setValue(int(l));
        self.s_slider.setValue(int(s))

        self.set_frame_color(QColor(int(r), int(g), int(b)))
        self._updating = False

    def update_from_cmyk(self):
        if self._updating: return
        self._updating = True

        c, m, y, k = self.c_slider.value(), self.m_slider.value(), self.y_slider.value(), self.k_slider.value()
        r, g, b = self.cmyk_to_rgb(c, m, y, k)
        self.r_slider.setValue(int(r));
        self.g_slider.setValue(int(g));
        self.b_slider.setValue(int(b))

        h, l, s = self.rgb_to_hls(r, g, b)
        self.h_slider.setValue(int(h));
        self.l_slider.setValue(int(l));
        self.s_slider.setValue(int(s))

        self.set_frame_color(QColor(int(r), int(g), int(b)))
        self._updating = False

    def update_from_hls(self):
        if self._updating: return
        self._updating = True

        h, l, s = self.h_slider.value(), self.l_slider.value(), self.s_slider.value()
        r, g, b = self.hls_to_rgb(h, l, s)
        self.r_slider.setValue(int(r));
        self.g_slider.setValue(int(g));
        self.b_slider.setValue(int(b))

        c, m, y, k = self.rgb_to_cmyk(r, g, b)
        self.c_slider.setValue(int(c));
        self.m_slider.setValue(int(m));
        self.y_slider.setValue(int(y));
        self.k_slider.setValue(int(k))

        self.set_frame_color(QColor(int(r), int(g), int(b)))
        self._updating = False

    def set_frame_color(self, color):
        palette = self.color_display.palette()
        palette.setColor(QPalette.Window, color)
        self.color_display.setPalette(palette)

    def choose_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.r_slider.setValue(color.red())
            self.g_slider.setValue(color.green())
            self.b_slider.setValue(color.blue())
            self.update_from_rgb()  # Обновляем все поля на основе нового RGB


# --- Точка входа в приложение ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ColorPickerApp()
    window.show()
    sys.exit(app.exec())