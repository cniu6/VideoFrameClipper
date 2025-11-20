from PyQt6.QtWidgets import QWidget, QToolButton, QMenu, QVBoxLayout, QSlider, QLabel, QWidgetAction
from PyQt6.QtCore import Qt, pyqtSignal

class SpeedControlWidget(QToolButton):
    speed_changed = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setText("1.0x")
        self.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus) # Prevent taking focus from hotkeys
        
        # Create the menu
        self.menu = QMenu(self)
        self.setMenu(self.menu)
        
        # Create the widget that goes inside the menu
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Label to show value while sliding
        self.value_label = QLabel("1.0x")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value_label)
        
        # Slider (0.2 to 10.0, mapped to integer 2-100)
        self.slider = QSlider(Qt.Orientation.Vertical)
        self.slider.setRange(2, 100) # 0.2x to 10.0x
        self.slider.setValue(10)     # 1.0x
        self.slider.setTickPosition(QSlider.TickPosition.TicksRight)
        self.slider.setTickInterval(10)
        self.slider.setMinimumHeight(150) # Make it tall enough
        self.slider.valueChanged.connect(self.on_slider_change)
        
        layout.addWidget(self.slider, 0, Qt.AlignmentFlag.AlignHCenter)
        
        # Add container to menu via QWidgetAction
        action = QWidgetAction(self)
        action.setDefaultWidget(container)
        self.menu.addAction(action)
        
        # Styling
        self.setStyleSheet("""
            QToolButton {
                background-color: #3d3d3d;
                border: 1px solid #555;
                color: white;
                padding: 5px 10px;
                border-radius: 3px;
                min-width: 60px;
            }
            QToolButton:hover { background-color: #4d4d4d; }
            QToolButton::menu-indicator { image: none; } 
        """)
        container.setStyleSheet("""
            background-color: #2b2b2b; 
            color: white; 
        """)
        self.value_label.setStyleSheet("font-weight: bold; margin-bottom: 5px;")

    def on_slider_change(self, value):
        speed = value / 10.0
        self.setText(f"{speed:.1f}x")
        self.value_label.setText(f"{speed:.1f}x")
        self.speed_changed.emit(speed)
