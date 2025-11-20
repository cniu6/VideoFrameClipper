from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

class TimelineWidget(QWidget):
    seek_requested = pyqtSignal(int) # Emitted while dragging (for visual update)
    seek_finished = pyqtSignal(int)  # Emitted when drag released (for audio sync)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration = 0
        self.position = 0
        self.markers = [] 
        self.setMinimumHeight(60)
        self.is_dragging = False 
        
    def set_duration(self, duration):
        self.duration = duration
        self.update()
        
    def set_position(self, position):
        if not self.is_dragging:
            self.position = position
            self.update()
        
    def add_marker(self, timestamp):
        if timestamp not in self.markers:
            self.markers.append(timestamp)
            self.markers.sort()
            self.update()
            
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor(50, 50, 50))
        
        if self.duration <= 0:
            return

        width = self.width()
        height = self.height()
        
        # Draw time axis
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawLine(0, height // 2, width, height // 2)
        
        # Draw markers
        painter.setBrush(QBrush(Qt.GlobalColor.red))
        painter.setPen(Qt.PenStyle.NoPen)
        for marker in self.markers:
            x = int((marker / self.duration) * width)
            painter.drawEllipse(x - 4, height // 2 - 4, 8, 8)
            
        # Draw playhead
        x_pos = int((self.position / self.duration) * width)
        painter.setBrush(QBrush(Qt.GlobalColor.cyan))
        painter.drawRect(x_pos - 2, 0, 4, height)

    def _calculate_time_from_x(self, x):
        if self.duration <= 0:
            return 0
        width = self.width()
        x = max(0, min(x, width))
        return int((x / width) * self.duration)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True
            timestamp = self._calculate_time_from_x(event.pos().x())
            self.position = timestamp 
            self.seek_requested.emit(timestamp) # Pause and seek video
            self.update()

    def mouseMoveEvent(self, event):
        if self.is_dragging:
            timestamp = self._calculate_time_from_x(event.pos().x())
            self.position = timestamp 
            self.seek_requested.emit(timestamp) # Update video frame
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = False
            timestamp = self._calculate_time_from_x(event.pos().x())
            self.seek_finished.emit(timestamp) # Resume audio/play
