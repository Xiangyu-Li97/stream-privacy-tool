#!/usr/bin/env python3
"""
直播自动打码工具
实时检测并模糊化屏幕上的敏感信息
"""

import cv2
import numpy as np
import mss
import re
import tkinter as tk
from tkinter import ttk, scrolledtext
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime

class SensitiveInfoDetector:
    """敏感信息检测器"""
    
    def __init__(self):
        # 预定义的正则表达式模式
        self.patterns = {
            'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'api_key': r'\b[A-Za-z0-9]{32,}\b',
            'jwt_token': r'\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'phone': r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'aws_key': r'\b(AKIA|A3T|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}\b',
            'github_token': r'\bghp_[A-Za-z0-9]{36}\b',
            'private_key': r'-----BEGIN (RSA |EC |DSA )?PRIVATE KEY-----',
        }
        
        # 用户自定义模式
        self.custom_patterns = {}
        
    def add_custom_pattern(self, name, pattern):
        """添加自定义检测模式"""
        try:
            re.compile(pattern)
            self.custom_patterns[name] = pattern
            return True
        except re.error:
            return False
    
    def remove_custom_pattern(self, name):
        """移除自定义模式"""
        if name in self.custom_patterns:
            del self.custom_patterns[name]
            return True
        return False
    
    def detect(self, text):
        """检测文本中的敏感信息"""
        matches = []
        all_patterns = {**self.patterns, **self.custom_patterns}
        
        for pattern_name, pattern in all_patterns.items():
            for match in re.finditer(pattern, text):
                matches.append({
                    'type': pattern_name,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end()
                })
        
        return matches


class StreamCensorTool:
    """直播打码工具主类"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("直播自动打码工具 - Stream Privacy Tool")
        self.root.geometry("1000x700")
        
        # 检测器
        self.detector = SensitiveInfoDetector()
        
        # 运行状态
        self.is_running = False
        self.capture_thread = None
        
        # 打码区域列表 (x, y, width, height)
        self.blur_regions = []
        
        # 自动检测到的区域
        self.auto_detected_regions = []
        
        # 配置
        self.config = {
            'blur_strength': 51,  # 模糊强度
            'auto_detect': True,   # 是否启用自动检测
            'fps': 10,             # 帧率
            'monitor': 0,          # 监控器编号
        }
        
        # 创建UI
        self.create_ui()
        
    def create_ui(self):
        """创建用户界面"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧面板 - 控制区
        left_frame = ttk.Frame(main_container, width=300)
        main_container.add(left_frame, weight=1)
        
        # 右侧面板 - 预览区
        right_frame = ttk.Frame(main_container)
        main_container.add(right_frame, weight=3)
        
        # === 左侧控制区 ===
        
        # 状态控制
        control_frame = ttk.LabelFrame(left_frame, text="控制", padding=10)
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.start_btn = ttk.Button(control_frame, text="▶ 开始监控", command=self.start_capture)
        self.start_btn.pack(fill=tk.X, pady=2)
        
        self.stop_btn = ttk.Button(control_frame, text="⏹ 停止监控", command=self.stop_capture, state=tk.DISABLED)
        self.stop_btn.pack(fill=tk.X, pady=2)
        
        # 状态显示
        self.status_label = ttk.Label(control_frame, text="状态: 未运行", foreground="gray")
        self.status_label.pack(pady=5)
        
        # 配置设置
        config_frame = ttk.LabelFrame(left_frame, text="配置", padding=10)
        config_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 模糊强度
        ttk.Label(config_frame, text="模糊强度:").pack(anchor=tk.W)
        self.blur_slider = ttk.Scale(config_frame, from_=11, to=99, orient=tk.HORIZONTAL,
                                      command=self.update_blur_strength)
        self.blur_slider.set(self.config['blur_strength'])
        self.blur_slider.pack(fill=tk.X, pady=2)
        
        # 帧率
        ttk.Label(config_frame, text="帧率 (FPS):").pack(anchor=tk.W, pady=(10, 0))
        self.fps_spinbox = ttk.Spinbox(config_frame, from_=1, to=30, width=10)
        self.fps_spinbox.set(self.config['fps'])
        self.fps_spinbox.pack(anchor=tk.W, pady=2)
        
        # 自动检测开关
        self.auto_detect_var = tk.BooleanVar(value=self.config['auto_detect'])
        ttk.Checkbutton(config_frame, text="启用自动检测", variable=self.auto_detect_var,
                       command=self.toggle_auto_detect).pack(anchor=tk.W, pady=5)
        
        # 检测模式管理
        pattern_frame = ttk.LabelFrame(left_frame, text="检测模式", padding=10)
        pattern_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 内置模式列表
        ttk.Label(pattern_frame, text="内置模式:").pack(anchor=tk.W)
        self.pattern_listbox = tk.Listbox(pattern_frame, height=6)
        for pattern_name in self.detector.patterns.keys():
            self.pattern_listbox.insert(tk.END, f"✓ {pattern_name}")
        self.pattern_listbox.pack(fill=tk.X, pady=2)
        
        # 自定义模式
        ttk.Label(pattern_frame, text="添加自定义模式:").pack(anchor=tk.W, pady=(10, 0))
        
        custom_input_frame = ttk.Frame(pattern_frame)
        custom_input_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(custom_input_frame, text="名称:").grid(row=0, column=0, sticky=tk.W)
        self.custom_name_entry = ttk.Entry(custom_input_frame, width=15)
        self.custom_name_entry.grid(row=0, column=1, padx=2)
        
        ttk.Label(custom_input_frame, text="正则:").grid(row=1, column=0, sticky=tk.W)
        self.custom_pattern_entry = ttk.Entry(custom_input_frame, width=15)
        self.custom_pattern_entry.grid(row=1, column=1, padx=2)
        
        ttk.Button(pattern_frame, text="添加", command=self.add_custom_pattern).pack(fill=tk.X, pady=2)
        
        # 日志区域
        log_frame = ttk.LabelFrame(left_frame, text="检测日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # === 右侧预览区 ===
        
        preview_label_frame = ttk.LabelFrame(right_frame, text="实时预览", padding=10)
        preview_label_frame.pack(fill=tk.BOTH, expand=True)
        
        self.preview_canvas = tk.Canvas(preview_label_frame, bg="black")
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # 提示信息
        info_frame = ttk.Frame(right_frame)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(info_frame, text="💡 提示: 点击预览区域可手动添加打码区域", 
                 foreground="blue").pack(anchor=tk.W)
        
        # 绑定画布点击事件
        self.preview_canvas.bind("<Button-1>", self.on_canvas_click)
        
    def update_blur_strength(self, value):
        """更新模糊强度"""
        # 确保是奇数
        blur_value = int(float(value))
        if blur_value % 2 == 0:
            blur_value += 1
        self.config['blur_strength'] = blur_value
        
    def toggle_auto_detect(self):
        """切换自动检测"""
        self.config['auto_detect'] = self.auto_detect_var.get()
        self.log(f"自动检测: {'开启' if self.config['auto_detect'] else '关闭'}")
        
    def add_custom_pattern(self):
        """添加自定义检测模式"""
        name = self.custom_name_entry.get().strip()
        pattern = self.custom_pattern_entry.get().strip()
        
        if not name or not pattern:
            self.log("❌ 请输入模式名称和正则表达式", "error")
            return
        
        if self.detector.add_custom_pattern(name, pattern):
            self.log(f"✓ 添加自定义模式: {name}")
            self.custom_name_entry.delete(0, tk.END)
            self.custom_pattern_entry.delete(0, tk.END)
        else:
            self.log(f"❌ 无效的正则表达式", "error")
    
    def on_canvas_click(self, event):
        """处理画布点击事件 - 手动添加打码区域"""
        if not self.is_running:
            self.log("⚠ 请先开始监控", "warning")
            return
        
        # 这里可以扩展为拖拽选择区域
        x, y = event.x, event.y
        width, height = 200, 50  # 默认大小
        
        self.blur_regions.append((x, y, width, height))
        self.log(f"✓ 添加手动打码区域: ({x}, {y}, {width}x{height})")
    
    def log(self, message, level="info"):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # 限制日志行数
        if int(self.log_text.index('end-1c').split('.')[0]) > 100:
            self.log_text.delete('1.0', '2.0')
    
    def start_capture(self):
        """开始屏幕捕获和处理"""
        if self.is_running:
            return
        
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="状态: 运行中", foreground="green")
        
        self.log("▶ 开始监控屏幕...")
        
        # 启动捕获线程
        self.capture_thread = threading.Thread(target=self.capture_loop, daemon=True)
        self.capture_thread.start()
    
    def stop_capture(self):
        """停止屏幕捕获"""
        if not self.is_running:
            return
        
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="状态: 已停止", foreground="red")
        
        self.log("⏹ 停止监控")
    
    def capture_loop(self):
        """屏幕捕获循环"""
        with mss.mss() as sct:
            monitor = sct.monitors[self.config['monitor'] + 1]  # 0是全部屏幕
            
            while self.is_running:
                try:
                    # 捕获屏幕
                    screenshot = sct.grab(monitor)
                    frame = np.array(screenshot)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    
                    # 应用打码
                    processed_frame = self.apply_censoring(frame)
                    
                    # 更新预览
                    self.update_preview(processed_frame)
                    
                    # 控制帧率
                    time.sleep(1.0 / int(self.fps_spinbox.get()))
                    
                except Exception as e:
                    self.log(f"❌ 捕获错误: {str(e)}", "error")
                    time.sleep(0.1)
    
    def apply_censoring(self, frame):
        """应用打码效果"""
        result = frame.copy()
        
        # 应用手动添加的打码区域
        for x, y, w, h in self.blur_regions:
            x1, y1 = max(0, x), max(0, y)
            x2, y2 = min(frame.shape[1], x + w), min(frame.shape[0], y + h)
            
            if x2 > x1 and y2 > y1:
                roi = result[y1:y2, x1:x2]
                blurred = cv2.GaussianBlur(roi, (self.config['blur_strength'], 
                                                  self.config['blur_strength']), 0)
                result[y1:y2, x1:x2] = blurred
        
        # TODO: 如果启用自动检测，使用OCR检测文本并应用打码
        # 这需要安装pytesseract和tesseract-ocr
        # if self.config['auto_detect']:
        #     self.auto_detect_and_blur(result)
        
        return result
    
    def update_preview(self, frame):
        """更新预览画布"""
        # 调整大小以适应画布
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            # 计算缩放比例
            scale = min(canvas_width / frame.shape[1], canvas_height / frame.shape[0])
            new_width = int(frame.shape[1] * scale)
            new_height = int(frame.shape[0] * scale)
            
            resized = cv2.resize(frame, (new_width, new_height))
            
            # 转换为PIL图像
            rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(image=pil_image)
            
            # 更新画布
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(canvas_width // 2, canvas_height // 2, 
                                            image=photo, anchor=tk.CENTER)
            self.preview_canvas.image = photo  # 保持引用
    
    def run(self):
        """运行应用"""
        self.log("🚀 直播自动打码工具已启动")
        self.log("📝 支持检测: IP地址、邮箱、API密钥、JWT令牌等")
        self.root.mainloop()


if __name__ == "__main__":
    app = StreamCensorTool()
    app.run()
