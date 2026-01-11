# Quick Start Guide 🚀

[中文](QUICKSTART.md) | **English**

## Get Started with Stream Privacy Tool in 5 Minutes

### Step 1: Install Dependencies

```bash
# Navigate to project directory
cd stream_privacy_tool

# Install Python dependencies
pip install -r requirements.txt

# Install system dependencies (if GUI is needed)
# Ubuntu/Debian:
sudo apt-get install python3-tk

# macOS:
brew install python-tk
```

### Step 2: Run Tests

Verify the tool is working correctly:

```bash
# Test the detector
python3 test_detector.py

# Run example (generate demo images)
python3 example_usage.py
```

If you see "All tests passed", the tool is ready!

### Step 3: Launch the Tool

#### Option A: Basic Version (Recommended)

```bash
python3 stream_censor.py
```

**Features**:
- ✅ Better performance, higher frame rate
- ✅ No additional dependencies required
- ✅ Suitable for most users

#### Option B: OCR Enhanced Version

```bash
# Install OCR dependencies first
pip install pytesseract
sudo apt-get install tesseract-ocr  # Ubuntu/Debian

# Run OCR version
python3 stream_censor_ocr.py
```

**Features**:
- ✅ Automatic text recognition
- ✅ Smart sensitive information detection
- ⚠️ Higher performance requirements

### Step 4: Basic Operations

1. **Click "Start Monitoring"** - Begin screen capture
2. **Drag Mouse** - Create censoring regions in preview window
3. **Adjust Parameters**:
   - Blur Strength: Control censoring effect
   - Frame Rate: Balance performance and smoothness
4. **View Logs** - See detected sensitive information

### Step 5: OBS Integration

1. Keep the censoring tool running
2. Add "Window Capture" source in OBS
3. Select the tool's preview window
4. Start streaming!

## Quick FAQ

### ❓ Tool running slowly?
- Lower frame rate to 5-10 FPS
- Use basic version instead of OCR version
- Close other resource-intensive programs

### ❓ Cannot start GUI?
- Ensure python3-tk is installed
- Check if running in graphical environment

### ❓ Not detecting sensitive information?
- Check logs for detection results
- Try adding custom detection patterns
- OCR version: Adjust detection interval

### ❓ How to add custom rules?
In the "Detection Patterns" area:
1. Enter pattern name (e.g., my_secret)
2. Enter regular expression (e.g., `\bMY_\w+\b`)
3. Click "Add"

## Next Steps

- 📖 Read the complete [README_EN.md](README_EN.md)
- 🔧 Check [example_usage.py](example_usage.py) for API usage
- 💡 Refer to the Live Coding Privacy Guide

## Need Help?

- Check error messages in the log window
- Run test scripts to diagnose issues
- See detailed instructions in README

---

**Happy streaming with privacy protection!** 🔒✨
