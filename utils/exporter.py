import cv2
import os
import numpy as np

def export_frames(video_path, output_dir, timestamps, roi_normalized=None, widget_aspect_ratio=None):
    """
    Export frames from video at specified timestamps.
    
    Args:
        video_path (str): Path to video file.
        output_dir (str): Directory to save images.
        timestamps (list): List of timestamps in milliseconds.
        roi_normalized (tuple): (x, y, w, h) as normalized values (0.0-1.0) relative to the player widget.
        widget_aspect_ratio (float): Aspect ratio (width/height) of the player widget.
        
    Returns:
        tuple: (success, message, output_path)
    """
    if not os.path.exists(video_path):
        return False, "Video file not found.", None
        
    if not timestamps:
        return False, "No markers set.", None

    # Ensure output directory exists
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    save_dir = os.path.join(output_dir, video_name)
    os.makedirs(save_dir, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return False, "Could not open video.", None
        
    vid_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    vid_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    vid_aspect_ratio = vid_width / vid_height if vid_height > 0 else 1.0
    
    crop_rect = None
    
    if roi_normalized and widget_aspect_ratio:
        rx, ry, rw, rh = roi_normalized
        
        # ... (Same calculations as before)
        if widget_aspect_ratio > vid_aspect_ratio:
            scale = 1.0 
            norm_vid_width = vid_aspect_ratio / widget_aspect_ratio
            x_offset = (1.0 - norm_vid_width) / 2.0
            y_offset = 0.0
            norm_vid_height = 1.0
        else:
            scale = 1.0 
            norm_vid_height = widget_aspect_ratio / vid_aspect_ratio
            y_offset = (1.0 - norm_vid_height) / 2.0
            x_offset = 0.0
            norm_vid_width = 1.0
            
        vx = (rx - x_offset) / norm_vid_width
        vy = (ry - y_offset) / norm_vid_height
        vw = rw / norm_vid_width
        vh = rh / norm_vid_height
        
        # Clip to 0-1
        vx = max(0.0, min(1.0, vx))
        vy = max(0.0, min(1.0, vy))
        vw = min(1.0 - vx, vw)
        vh = min(1.0 - vy, vh)
        
        # Convert to pixel coords
        x_px = int(vx * vid_width)
        y_px = int(vy * vid_height)
        w_px = int(vw * vid_width)
        h_px = int(vh * vid_height)
        
        # Sanity check
        if w_px > 0 and h_px > 0:
            # Ensure within bounds
            x_px = max(0, x_px)
            y_px = max(0, y_px)
            w_px = min(int(vid_width) - x_px, w_px)
            h_px = min(int(vid_height) - y_px, h_px)
            
            crop_rect = (x_px, y_px, w_px, h_px)
            
    count = 0
    for ts in timestamps:
        cap.set(cv2.CAP_PROP_POS_MSEC, ts)
        ret, frame = cap.read()
        if ret:
            if crop_rect:
                x, y, w, h = crop_rect
                frame = frame[y:y+h, x:x+w]
                
            filename = f"{video_name}-{int(ts)}.jpg"
            
            # Handle Windows path encoding if necessary (usually standard open handles it, 
            # but cv2.imwrite might have issues with unicode paths on Windows. 
            # Using cv2.imencode + tofile is safer for unicode paths)
            
            out_path = os.path.join(save_dir, filename)
            
            try:
                is_success, im_buf_arr = cv2.imencode(".jpg", frame)
                if is_success:
                    im_buf_arr.tofile(out_path)
                    count += 1
            except Exception as e:
                print(f"Error saving frame: {e}")
            
    cap.release()
    
    if count == 0:
        return False, "Exported 0 images. Check video integrity or timestamps.", save_dir
        
    return True, f"Successfully exported {count} images to {save_dir}", save_dir
