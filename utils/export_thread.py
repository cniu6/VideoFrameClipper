from PyQt6.QtCore import QThread, pyqtSignal
import cv2
import os
import numpy as np

class ExportWorker(QThread):
    progress_updated = pyqtSignal(int) # 0-100
    finished_signal = pyqtSignal(bool, str, str) # success, message, save_dir
    
    def __init__(self, video_path, output_dir, timestamps, roi_normalized, widget_aspect_ratio):
        super().__init__()
        self.video_path = video_path
        self.output_dir = output_dir
        self.timestamps = timestamps
        self.roi_normalized = roi_normalized
        self.widget_aspect_ratio = widget_aspect_ratio
        self.is_cancelled = False

    def run(self):
        if not os.path.exists(self.video_path):
            self.finished_signal.emit(False, "Video file not found.", "")
            return
            
        video_name = os.path.splitext(os.path.basename(self.video_path))[0]
        save_dir = os.path.join(self.output_dir, video_name)
        os.makedirs(save_dir, exist_ok=True)
        
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            self.finished_signal.emit(False, "Could not open video.", "")
            return
            
        vid_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        vid_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        vid_aspect_ratio = vid_width / vid_height if vid_height > 0 else 1.0
        
        crop_rect = None
        
        # Calculate ROI (Copied logic to ensure thread independence)
        if self.roi_normalized and self.widget_aspect_ratio:
            rx, ry, rw, rh = self.roi_normalized
            
            if self.widget_aspect_ratio > vid_aspect_ratio:
                scale = 1.0 
                norm_vid_width = vid_aspect_ratio / self.widget_aspect_ratio
                x_offset = (1.0 - norm_vid_width) / 2.0
                y_offset = 0.0
                norm_vid_height = 1.0
            else:
                scale = 1.0 
                norm_vid_height = self.widget_aspect_ratio / vid_aspect_ratio
                y_offset = (1.0 - norm_vid_height) / 2.0
                x_offset = 0.0
                norm_vid_width = 1.0
                
            vx = (rx - x_offset) / norm_vid_width
            vy = (ry - y_offset) / norm_vid_height
            vw = rw / norm_vid_width
            vh = rh / norm_vid_height
            
            vx = max(0.0, min(1.0, vx))
            vy = max(0.0, min(1.0, vy))
            vw = min(1.0 - vx, vw)
            vh = min(1.0 - vy, vh)
            
            x_px = int(vx * vid_width)
            y_px = int(vy * vid_height)
            w_px = int(vw * vid_width)
            h_px = int(vh * vid_height)
            
            if w_px > 0 and h_px > 0:
                x_px = max(0, x_px)
                y_px = max(0, y_px)
                w_px = min(int(vid_width) - x_px, w_px)
                h_px = min(int(vid_height) - y_px, h_px)
                crop_rect = (x_px, y_px, w_px, h_px)
        
        total = len(self.timestamps)
        count = 0
        
        for i, ts in enumerate(self.timestamps):
            if self.is_cancelled:
                break
                
            cap.set(cv2.CAP_PROP_POS_MSEC, ts)
            ret, frame = cap.read()
            if ret:
                if crop_rect:
                    x, y, w, h = crop_rect
                    frame = frame[y:y+h, x:x+w]
                
                filename = f"{video_name}-{int(ts)}.jpg"
                out_path = os.path.join(save_dir, filename)
                
                try:
                    is_success, im_buf_arr = cv2.imencode(".jpg", frame)
                    if is_success:
                        im_buf_arr.tofile(out_path)
                        count += 1
                except Exception as e:
                    print(f"Error saving frame: {e}")
            
            # Emit progress
            progress = int((i + 1) / total * 100)
            self.progress_updated.emit(progress)
            
        cap.release()
        
        if self.is_cancelled:
             self.finished_signal.emit(False, "已取消导出", save_dir)
        elif count == 0:
             self.finished_signal.emit(False, "导出失败或未导出任何图片", save_dir)
        else:
             self.finished_signal.emit(True, f"成功导出 {count} 张图片", save_dir)

    def cancel(self):
        self.is_cancelled = True

