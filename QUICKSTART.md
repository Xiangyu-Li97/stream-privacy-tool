# 快速开始指南 🚀

**中文** | [English](QUICKSTART_EN.md)

## 5分钟上手直播打码工具

### 第一步：安装依赖

```bash
# 进入项目目录
cd stream_privacy_tool

# 安装Python依赖
pip install -r requirements.txt

# 安装系统依赖（如果需要GUI）
# Ubuntu/Debian:
sudo apt-get install python3-tk

# macOS:
brew install python-tk
```

### 第二步：运行测试

验证工具是否正常工作：

```bash
# 测试检测器
python3 test_detector.py

# 运行示例（生成演示图像）
python3 example_usage.py
```

如果看到"所有测试通过"，说明工具已准备就绪！

### 第三步：启动工具

#### 方式A：基础版（推荐）

```bash
python3 stream_censor.py
```

**特点**：
- ✅ 性能更好，帧率更高
- ✅ 无需额外依赖
- ✅ 适合大多数用户

#### 方式B：OCR增强版

```bash
# 先安装OCR依赖
pip install pytesseract
sudo apt-get install tesseract-ocr  # Ubuntu/Debian

# 运行OCR版本
python3 stream_censor_ocr.py
```

**特点**：
- ✅ 自动文本识别
- ✅ 智能检测敏感信息
- ⚠️ 性能要求较高

### 第四步：基本操作

1. **点击"开始监控"** - 开始捕获屏幕
2. **拖拽鼠标** - 在预览窗口创建打码区域
3. **调整参数**：
   - 模糊强度：控制打码效果
   - 帧率：平衡性能和流畅度
4. **查看日志** - 了解检测到的敏感信息

### 第五步：与OBS集成

1. 保持打码工具运行
2. 在OBS中添加"窗口捕获"源
3. 选择打码工具的预览窗口
4. 开始直播！

## 常见问题速查

### ❓ 工具运行缓慢？
- 降低帧率到5-10 FPS
- 使用基础版而非OCR版
- 关闭其他占用资源的程序

### ❓ 无法启动GUI？
- 确保安装了python3-tk
- 检查是否在图形界面环境中运行

### ❓ 检测不到敏感信息？
- 检查日志查看检测结果
- 尝试添加自定义检测模式
- OCR版：调整检测间隔

### ❓ 如何添加自定义规则？
在"检测模式"区域：
1. 输入模式名称（如：my_secret）
2. 输入正则表达式（如：`\bMY_\w+`）
3. 点击"添加"

## 下一步

- 📖 阅读完整的 [README.md](README.md)
- 🔧 查看 [example_usage.py](example_usage.py) 了解API用法
- 💡 参考 [直播隐私保护指南](../live_coding_privacy_guide.md)

## 需要帮助？

- 检查日志窗口的错误信息
- 运行测试脚本诊断问题
- 查看README中的详细说明

---

**祝您直播愉快，隐私无忧！** 🔒✨
