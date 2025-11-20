from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal, QSize
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

class OverlayWidget(QWidget):
    roi_changed = pyqtSignal(QRect) # Emits the selected rect in widget coordinates

    def __init__(self, parent=None):
        super().__init__(parent)
        # Default to transparent for mouse events (disabled initially)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.selection_rect = QRect()
        
        # State
        self.drag_handle = None # None, 'tl', 'tr', 'bl', 'br', 'move'
        self.last_mouse_pos = QPoint()
        self.handle_size = 8
        
    def set_drawing_enabled(self, enabled):
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, not enabled)
        self.update()
        if enabled:
            # Initialize a default rect if none exists
            if self.selection_rect.isNull():
                w, h = self.width(), self.height()
                self.selection_rect = QRect(w//4, h//4, w//2, h//2)
                self.roi_changed.emit(self.selection_rect)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def paintEvent(self, event):
        # Only draw if enabled (not transparent for mouse)
        if self.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents):
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.selection_rect
        if rect.isNull():
            return
            
        # 1. Dim the background (outside selection)
        # This creates the "spotlight" effect
        path = pyqtSignal
        bg_color = QColor(0, 0, 0, 100)
        full_rect = self.rect()
        
        # Draw top, bottom, left, right dimming areas
        # Top
        painter.fillRect(0, 0, full_rect.width(), rect.top(), bg_color)
        # Bottom
        painter.fillRect(0, rect.bottom() + 1, full_rect.width(), full_rect.height() - rect.bottom(), bg_color)
        # Left
        painter.fillRect(0, rect.top(), rect.left(), rect.height(), bg_color)
        # Right
        painter.fillRect(rect.right() + 1, rect.top(), full_rect.width() - rect.right(), rect.height(), bg_color)

        # 2. Draw Selection Border
        pen = QPen(Qt.GlobalColor.red, 2, Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)
        
        # 3. Draw Handles
        painter.setBrush(QBrush(Qt.GlobalColor.white))
        painter.setPen(QPen(Qt.GlobalColor.black, 1))
        
        handles = self._get_handles(rect)
        for pos, handle_rect in handles.items():
            painter.drawRect(handle_rect)

    def _get_handles(self, rect):
        hs = self.handle_size
        return {
            'tl': QRect(rect.left(), rect.top(), hs, hs),
            'tr': QRect(rect.right() - hs, rect.top(), hs, hs),
            'bl': QRect(rect.left(), rect.bottom() - hs, hs, hs),
            'br': QRect(rect.right() - hs, rect.bottom() - hs, hs, hs)
        }

    def _hit_test(self, pos):
        rect = self.selection_rect
        if rect.isNull():
            return None
            
        handles = self._get_handles(rect)
        for name, h_rect in handles.items():
            if h_rect.contains(pos):
                return name
        
        if rect.contains(pos):
            return 'move'
            
        return None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_mouse_pos = event.pos()
            self.drag_handle = self._hit_test(event.pos())
            
            if self.drag_handle is None:
                # Clicked outside, maybe create new rect or ignore? 
                # For now, let's allow creating new rect if clicked outside
                self.drag_handle = 'new'
                self.start_pos = event.pos()
                self.selection_rect = QRect(event.pos(), QSize(0,0))
                self.update()

    def mouseMoveEvent(self, event):
        pos = event.pos()
        
        # Update cursor shape based on hover
        if not self.last_mouse_pos or event.buttons() == Qt.MouseButton.NoButton:
            hit = self._hit_test(pos)
            if hit in ['tl', 'br']:
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif hit in ['tr', 'bl']:
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif hit == 'move':
                self.setCursor(Qt.CursorShape.SizeAllCursor)
            else:
                self.setCursor(Qt.CursorShape.CrossCursor)
            return

        # Handle Dragging
        dx = pos.x() - self.last_mouse_pos.x()
        dy = pos.y() - self.last_mouse_pos.y()
        
        rect = self.selection_rect
        
        if self.drag_handle == 'move':
            rect.translate(dx, dy)
            # Constrain to screen
            rect = rect.intersected(self.rect())
            
        elif self.drag_handle == 'tl':
            rect.setTopLeft(pos)
        elif self.drag_handle == 'tr':
            rect.setTopRight(pos)
        elif self.drag_handle == 'bl':
            rect.setBottomLeft(pos)
        elif self.drag_handle == 'br':
            rect.setBottomRight(pos)
        elif self.drag_handle == 'new':
            rect = QRect(self.start_pos, pos).normalized()
            
        self.selection_rect = rect.normalized()
        self.last_mouse_pos = pos
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_handle = None
            self.roi_changed.emit(self.selection_rect)
            self.update()
            
    def get_normalized_rect(self):
        if self.selection_rect.isNull() or self.selection_rect.isEmpty():
            return None
        
        w = self.width()
        h = self.height()
        if w == 0 or h == 0:
            return None
            
        r = self.selection_rect
        return (r.x() / w, r.y() / h, r.width() / w, r.height() / h)

    def clear_selection(self):
        self.selection_rect = QRect()
        self.update()
