#!/usr/bin/env python3
"""
直播自动打码工具 - OCR增强版
支持实时OCR文本识别和敏感信息自动打码
需要安装: pytesseract 和 tesseract-ocr
"""

import cv2
import numpy as np
import mss
import re
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime

# 尝试导入OCR库
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("警告: pytesseract未安装，OCR功能将不可用")


class SensitiveInfoDetector:
    """敏感信息检测器"""
    
    def __init__(self):
        # 预定义的正则表达式模式
        self.patterns = {
            'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'api_key': r'\b[A-Za-z0-9]{32,}\b',
            'jwt_token': r'\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b',
            'aws_key': r'\b(AKIA|A3T|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}\b',
            'github_token': r'\bghp_[A-Za-z0-9]{36}\b',
            'password_field': r'(password|passwd|pwd|secret|token|key)\s*[:=]\s*\S+',
        }
        
        self.custom_patterns = {}
        
    def add_custom_pattern(self, name, pattern):
        """添加自定义检测模式"""
        try:
            re.compile(pattern)
            self.custom_patterns[name] = pattern
            return True
        except re.error:
            return False
    
    def detect(self, text):
        """检测文本中的敏感信息"""
        matches = []
        all_patterns = {**self.patterns, **self.custom_patterns}
        
        for pattern_name, pattern in all_patterns.items():
            for match in re.finditer(pattern, text, re.IGNORECASE):
                matches.append({
                    'type': pattern_name,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end()
                })
        
        return matches


class OCRProcessor:
    """OCR文本识别处理器"""
    
    def __init__(self):
        self.enabled = OCR_AVAILABLE
        if self.enabled:
            # 配置tesseract
            # pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'  # Linux
            pass
    
    def extract_text_regions(self, frame):
        """从图像中提取文本区域"""
        if not self.enabled:
            return []
        
        try:
            # 转换为灰度图
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # 使用pytesseract获取文本框位置
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            text_regions = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                if text:  # 只处理非空文本
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    conf = int(data['conf'][i])
                    
                    if conf > 30:  # 置信度阈值
                        text_regions.append({
                            'text': text,
                            'bbox': (x, y, w, h),
                            'confidence': conf
                        })
            
            return text_regions
            
        except Exception as e:
            print(f"OCR处理错误: {e}")
            return []


class StreamCensorToolOCR:
    """直播打码工具主类 - OCR增强版"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("直播自动打码工具 (OCR增强版)")
        self.root.geometry("1200x750")
        
        # 检测器
        self.detector = SensitiveInfoDetector()
        self.ocr_processor = OCRProcessor()
        
        # 运行状态
        self.is_running = False
        self.capture_thread = None
        
        # 打码区域
        self.manual_blur_regions = []  # 手动添加的区域
        self.auto_blur_regions = []    # 自动检测的区域
        
        # 配置
        self.config = {
            'blur_strength': 51,
            'auto_detect': True,
            'fps': 5,  # OCR版本降低默认帧率
            'monitor': 0,
            'ocr_interval': 2,  # OCR检测间隔（秒）
            'expand_margin': 10,  # 扩展打码区域边距
        }
        
        # OCR计时器
        self.last_ocr_time = 0
        
        # 统计信息
        self.stats = {
            'detections': 0,
            'frames': 0,
        }
        
        # 创建UI
        self.create_ui()
        
        # 检查OCR可用性
        if not self.ocr_processor.enabled:
            messagebox.showwarning("OCR不可用", 
                                  "pytesseract未安装，自动检测功能将不可用。\n"
                                  "请安装: pip install pytesseract")
            self.auto_detect_var.set(False)
            self.config['auto_detect'] = False
    
    def create_ui(self):
        """创建用户界面"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧面板
        left_frame = ttk.Frame(main_container, width=350)
        main_container.add(left_frame, weight=1)
        
        # 右侧面板
        right_frame = ttk.Frame(main_container)
        main_container.add(right_frame, weight=3)
        
        # === 左侧控制区 ===
        
        # 控制按钮
        control_frame = ttk.LabelFrame(left_frame, text="控制", padding=10)
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.start_btn = ttk.Button(control_frame, text="▶ 开始监控", 
                                    command=self.start_capture)
        self.start_btn.pack(fill=tk.X, pady=2)
        
        self.stop_btn = ttk.Button(control_frame, text="⏹ 停止监控", 
                                   command=self.stop_capture, state=tk.DISABLED)
        self.stop_btn.pack(fill=tk.X, pady=2)
        
        self.clear_btn = ttk.Button(control_frame, text="🗑 清除手动区域", 
                                    command=self.clear_manual_regions)
        self.clear_btn.pack(fill=tk.X, pady=2)
        
        # 状态
        status_frame = ttk.Frame(control_frame)
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="状态: 未运行", 
                                      foreground="gray")
        self.status_label.pack(anchor=tk.W)
        
        self.stats_label = ttk.Label(status_frame, text="检测: 0 | 帧: 0", 
                                     foreground="gray")
        self.stats_label.pack(anchor=tk.W)
        
        # 配置
        config_frame = ttk.LabelFrame(left_frame, text="配置", padding=10)
        config_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 模糊强度
        ttk.Label(config_frame, text="模糊强度:").pack(anchor=tk.W)
        self.blur_slider = ttk.Scale(config_frame, from_=11, to=99, 
                                     orient=tk.HORIZONTAL,
                                     command=self.update_blur_strength)
        self.blur_slider.set(self.config['blur_strength'])
        self.blur_slider.pack(fill=tk.X, pady=2)
        self.blur_label = ttk.Label(config_frame, 
                                    text=f"当前: {self.config['blur_strength']}")
        self.blur_label.pack(anchor=tk.W)
        
        # 帧率
        fps_frame = ttk.Frame(config_frame)
        fps_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(fps_frame, text="帧率:").pack(side=tk.LEFT)
        self.fps_spinbox = ttk.Spinbox(fps_frame, from_=1, to=30, width=8)
        self.fps_spinbox.set(self.config['fps'])
        self.fps_spinbox.pack(side=tk.LEFT, padx=5)
        
        # OCR间隔
        ocr_frame = ttk.Frame(config_frame)
        ocr_frame.pack(fill=tk.X, pady=5)
        ttk.Label(ocr_frame, text="OCR间隔(秒):").pack(side=tk.LEFT)
        self.ocr_spinbox = ttk.Spinbox(ocr_frame, from_=1, to=10, width=8)
        self.ocr_spinbox.set(self.config['ocr_interval'])
        self.ocr_spinbox.pack(side=tk.LEFT, padx=5)
        
        # 自动检测
        self.auto_detect_var = tk.BooleanVar(value=self.config['auto_detect'])
        ttk.Checkbutton(config_frame, text="启用OCR自动检测", 
                       variable=self.auto_detect_var,
                       command=self.toggle_auto_detect).pack(anchor=tk.W, pady=5)
        
        # 检测模式
        pattern_frame = ttk.LabelFrame(left_frame, text="检测模式", padding=10)
        pattern_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Label(pattern_frame, text="内置模式:").pack(anchor=tk.W)
        
        # 创建滚动列表
        list_frame = ttk.Frame(pattern_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=2)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.pattern_listbox = tk.Listbox(list_frame, height=8, 
                                          yscrollcommand=scrollbar.set)
        self.pattern_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.pattern_listbox.yview)
        
        for pattern_name in self.detector.patterns.keys():
            self.pattern_listbox.insert(tk.END, f"✓ {pattern_name}")
        
        # 自定义模式
        ttk.Label(pattern_frame, text="添加自定义:").pack(anchor=tk.W, pady=(10, 0))
        self.custom_name_entry = ttk.Entry(pattern_frame)
        self.custom_name_entry.pack(fill=tk.X, pady=2)
        self.custom_name_entry.insert(0, "模式名称")
        
        self.custom_pattern_entry = ttk.Entry(pattern_frame)
        self.custom_pattern_entry.pack(fill=tk.X, pady=2)
        self.custom_pattern_entry.insert(0, "正则表达式")
        
        ttk.Button(pattern_frame, text="添加", 
                  command=self.add_custom_pattern).pack(fill=tk.X, pady=2)
        
        # 日志
        log_frame = ttk.LabelFrame(left_frame, text="检测日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=6, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # === 右侧预览区 ===
        
        preview_frame = ttk.LabelFrame(right_frame, text="实时预览 (点击添加打码区域)", 
                                      padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True)
        
        self.preview_canvas = tk.Canvas(preview_frame, bg="black", cursor="crosshair")
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绑定鼠标事件
        self.preview_canvas.bind("<Button-1>", self.on_canvas_click_start)
        self.preview_canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.preview_canvas.bind("<ButtonRelease-1>", self.on_canvas_click_end)
        
        self.drag_start = None
        self.drag_rect = None
        
        # 提示
        info_frame = ttk.Frame(right_frame)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(info_frame, 
                 text="💡 拖拽鼠标创建打码区域 | 绿色=手动 | 红色=自动检测", 
                 foreground="blue").pack(anchor=tk.W)
    
    def update_blur_strength(self, value):
        """更新模糊强度"""
        blur_value = int(float(value))
        if blur_value % 2 == 0:
            blur_value += 1
        self.config['blur_strength'] = blur_value
        self.blur_label.config(text=f"当前: {blur_value}")
    
    def toggle_auto_detect(self):
        """切换自动检测"""
        self.config['auto_detect'] = self.auto_detect_var.get()
        status = "开启" if self.config['auto_detect'] else "关闭"
        self.log(f"OCR自动检测: {status}")
    
    def add_custom_pattern(self):
        """添加自定义模式"""
        name = self.custom_name_entry.get().strip()
        pattern = self.custom_pattern_entry.get().strip()
        
        if name in ["模式名称", ""] or pattern in ["正则表达式", ""]:
            self.log("❌ 请输入有效的名称和正则", "error")
            return
        
        if self.detector.add_custom_pattern(name, pattern):
            self.log(f"✓ 添加: {name}")
            self.pattern_listbox.insert(tk.END, f"✓ {name} (自定义)")
            self.custom_name_entry.delete(0, tk.END)
            self.custom_pattern_entry.delete(0, tk.END)
        else:
            self.log("❌ 无效的正则表达式", "error")
    
    def clear_manual_regions(self):
        """清除手动添加的区域"""
        self.manual_blur_regions.clear()
        self.log("🗑 已清除所有手动区域")
    
    def on_canvas_click_start(self, event):
        """开始拖拽"""
        self.drag_start = (event.x, event.y)
        if self.drag_rect:
            self.preview_canvas.delete(self.drag_rect)
        self.drag_rect = None
    
    def on_canvas_drag(self, event):
        """拖拽中"""
        if self.drag_start:
            if self.drag_rect:
                self.preview_canvas.delete(self.drag_rect)
            
            x1, y1 = self.drag_start
            x2, y2 = event.x, event.y
            
            self.drag_rect = self.preview_canvas.create_rectangle(
                x1, y1, x2, y2, outline="green", width=2, dash=(5, 5))
    
    def on_canvas_click_end(self, event):
        """结束拖拽"""
        if self.drag_start and self.is_running:
            x1, y1 = self.drag_start
            x2, y2 = event.x, event.y
            
            # 确保坐标正确
            x = min(x1, x2)
            y = min(y1, y2)
            w = abs(x2 - x1)
            h = abs(y2 - y1)
            
            if w > 10 and h > 10:  # 最小尺寸
                self.manual_blur_regions.append((x, y, w, h))
                self.log(f"✓ 添加手动区域: ({x}, {y}, {w}x{h})")
        
        if self.drag_rect:
            self.preview_canvas.delete(self.drag_rect)
        self.drag_start = None
        self.drag_rect = None
    
    def log(self, message, level="info"):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        
        if int(self.log_text.index('end-1c').split('.')[0]) > 100:
            self.log_text.delete('1.0', '2.0')
    
    def start_capture(self):
        """开始捕获"""
        if self.is_running:
            return
        
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="状态: 运行中", foreground="green")
        
        self.stats = {'detections': 0, 'frames': 0}
        self.log("▶ 开始监控...")
        
        self.capture_thread = threading.Thread(target=self.capture_loop, daemon=True)
        self.capture_thread.start()
    
    def stop_capture(self):
        """停止捕获"""
        if not self.is_running:
            return
        
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="状态: 已停止", foreground="red")
        
        self.log("⏹ 停止监控")
    
    def capture_loop(self):
        """捕获循环"""
        with mss.mss() as sct:
            monitor = sct.monitors[self.config['monitor'] + 1]
            
            while self.is_running:
                try:
                    screenshot = sct.grab(monitor)
                    frame = np.array(screenshot)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    
                    # OCR检测
                    current_time = time.time()
                    if (self.config['auto_detect'] and 
                        current_time - self.last_ocr_time >= int(self.ocr_spinbox.get())):
                        self.perform_ocr_detection(frame)
                        self.last_ocr_time = current_time
                    
                    # 应用打码
                    processed_frame = self.apply_censoring(frame)
                    
                    # 更新预览
                    self.update_preview(processed_frame)
                    
                    # 更新统计
                    self.stats['frames'] += 1
                    self.stats_label.config(
                        text=f"检测: {self.stats['detections']} | 帧: {self.stats['frames']}")
                    
                    time.sleep(1.0 / int(self.fps_spinbox.get()))
                    
                except Exception as e:
                    self.log(f"❌ 错误: {str(e)}", "error")
                    time.sleep(0.1)
    
    def perform_ocr_detection(self, frame):
        """执行OCR检测"""
        if not self.ocr_processor.enabled:
            return
        
        try:
            text_regions = self.ocr_processor.extract_text_regions(frame)
            
            # 清除旧的自动检测区域
            self.auto_blur_regions.clear()
            
            for region in text_regions:
                text = region['text']
                matches = self.detector.detect(text)
                
                if matches:
                    x, y, w, h = region['bbox']
                    # 扩展边距
                    margin = self.config['expand_margin']
                    x = max(0, x - margin)
                    y = max(0, y - margin)
                    w += margin * 2
                    h += margin * 2
                    
                    self.auto_blur_regions.append((x, y, w, h))
                    self.stats['detections'] += 1
                    
                    for match in matches:
                        self.log(f"🔍 检测到 {match['type']}: {match['text'][:20]}...")
                        
        except Exception as e:
            self.log(f"❌ OCR错误: {str(e)}", "error")
    
    def apply_censoring(self, frame):
        """应用打码"""
        result = frame.copy()
        
        # 应用所有打码区域
        all_regions = self.manual_blur_regions + self.auto_blur_regions
        
        for x, y, w, h in all_regions:
            x1, y1 = max(0, int(x)), max(0, int(y))
            x2, y2 = min(frame.shape[1], int(x + w)), min(frame.shape[0], int(y + h))
            
            if x2 > x1 and y2 > y1:
                roi = result[y1:y2, x1:x2]
                blurred = cv2.GaussianBlur(roi, 
                                          (self.config['blur_strength'], 
                                           self.config['blur_strength']), 0)
                result[y1:y2, x1:x2] = blurred
        
        return result
    
    def update_preview(self, frame):
        """更新预览"""
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            scale = min(canvas_width / frame.shape[1], 
                       canvas_height / frame.shape[0])
            new_width = int(frame.shape[1] * scale)
            new_height = int(frame.shape[0] * scale)
            
            resized = cv2.resize(frame, (new_width, new_height))
            
            # 绘制打码区域标记
            for x, y, w, h in self.manual_blur_regions:
                x1, y1 = int(x * scale), int(y * scale)
                x2, y2 = int((x + w) * scale), int((y + h) * scale)
                cv2.rectangle(resized, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            for x, y, w, h in self.auto_blur_regions:
                x1, y1 = int(x * scale), int(y * scale)
                x2, y2 = int((x + w) * scale), int((y + h) * scale)
                cv2.rectangle(resized, (x1, y1), (x2, y2), (0, 0, 255), 2)
            
            rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(image=pil_image)
            
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(canvas_width // 2, 
                                            canvas_height // 2, 
                                            image=photo, anchor=tk.CENTER)
            self.preview_canvas.image = photo
    
    def run(self):
        """运行应用"""
        self.log("🚀 直播自动打码工具 (OCR增强版) 已启动")
        if self.ocr_processor.enabled:
            self.log("✓ OCR功能可用")
        else:
            self.log("⚠ OCR功能不可用，请安装pytesseract")
        self.root.mainloop()


if __name__ == "__main__":
    app = StreamCensorToolOCR()
    app.run()
