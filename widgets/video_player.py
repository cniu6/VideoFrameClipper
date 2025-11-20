from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QSizePolicy
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtCore import Qt, pyqtSignal, QUrl, QSizeF
from widgets.overlay import OverlayWidget

class VideoPlayerWidget(QGraphicsView):
    duration_changed = pyqtSignal(int)
    position_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 1. Setup Scene and View
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setBackgroundBrush(Qt.GlobalColor.black)
        # Disable scrollbars
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Optimization
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        
        # 2. Video Item
        self.video_item = QGraphicsVideoItem()
        self.video_item.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        self.scene.addItem(self.video_item)
        
        # 3. Player Setup
        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)
        self.media_player.setVideoOutput(self.video_item)
        
        # 4. Overlay (Child of View, sits on top of Scene)
        # Because it's a child widget of the viewport/view, it draws on top of QGraphics items.
        self.overlay_widget = OverlayWidget(self)
        
        # Connect signals
        self.media_player.durationChanged.connect(self.duration_changed.emit)
        self.media_player.positionChanged.connect(self.position_changed.emit)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Resize video item to fit view
        size = event.size()
        view_size = QSizeF(size.width(), size.height())
        self.video_item.setSize(view_size)
        self.scene.setSceneRect(0, 0, size.width(), size.height())
        
        # Resize overlay to match view
        self.overlay_widget.resize(size)
        self.overlay_widget.raise_()

    def load_video(self, path):
        self.media_player.setSource(QUrl.fromLocalFile(path))
        self.media_player.play()
        
    def toggle_play_pause(self):
        if self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.media_player.pause()
        else:
            self.media_player.play()
            
    def toggle_audio(self, enabled):
        self.audio_output.setMuted(not enabled)
        
    def get_roi_normalized(self):
        # Need to account for black bars if AspectRatioMode is KeepAspectRatio
        # However, VideoWidget logic in exporter handled this via widget_aspect_ratio.
        # Here, QGraphicsVideoItem handles aspect ratio inside the scene rect.
        # The overlay covers the whole view.
        return self.overlay_widget.get_normalized_rect()
        
    def set_playback_rate(self, rate):
        self.media_player.setPlaybackRate(rate)
        
    # Explicitly ignore drag events so they bubble up to MainWindow
    def dragEnterEvent(self, event):
        event.ignore()

    def dragMoveEvent(self, event):
        event.ignore()

    def dropEvent(self, event):
        event.ignore()
