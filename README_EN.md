# Stream Privacy Tool 🔒

[中文](README.md) | **English**

A Python-based real-time screen monitoring and sensitive information censoring tool for live coding streams, protecting your privacy while broadcasting.

## Features

### 🎯 Core Capabilities

- **Real-time Screen Monitoring**: Capture and process screen content in real-time
- **Intelligent Sensitive Information Detection**: Automatically identify IP addresses, emails, API keys, JWT tokens, etc.
- **Manual Censoring Regions**: Create custom blur regions by dragging the mouse
- **Adjustable Blur Strength**: Customize the censoring effect based on your needs
- **Live Preview**: View the censored result in real-time
- **Detection Logging**: Record all detected sensitive information

### 🔍 Built-in Detection Patterns

| Type | Description | Example |
|------|-------------|---------|
| **IP Address** | IPv4 addresses | `192.168.1.1` |
| **Email** | Email addresses | `user@example.com` |
| **API Key** | 32+ character alphanumeric strings | `a1b2c3d4e5f6...` |
| **JWT Token** | JSON Web Tokens | `eyJhbGc...` |
| **AWS Key** | AWS access keys | `AKIAIOSFODNN7EXAMPLE` |
| **GitHub Token** | GitHub personal access tokens | `ghp_xxxxxxxxxxxx` |
| **Password Field** | Fields containing password/secret keywords | `password=123456` |

### ✨ Advanced Features (OCR Version)

- **OCR Text Recognition**: Automatically recognize text content on screen
- **Smart Region Detection**: Automatically locate regions containing sensitive information
- **Configurable Detection Interval**: Balance performance and detection frequency

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install OCR Support (Optional, OCR version only)

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim
```

#### macOS
```bash
brew install tesseract tesseract-lang
```

#### Windows
Download and install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)

## Usage

### Basic Version (Recommended)

Suitable for most users with better performance:

```bash
python3 stream_censor.py
```

### OCR Enhanced Version

Supports automatic text recognition, requires tesseract installation:

```bash
python3 stream_censor_ocr.py
```

## Operation Guide

### Basic Operations

1. **Start Monitoring**: Click the "Start Monitoring" button
2. **Configure Parameters**:
   - Blur Strength: Control the censoring effect (11-99)
   - Frame Rate: Balance performance and smoothness (1-30 FPS)
   - Enable/Disable Auto Detection
3. **Add Censoring Regions**:
   - **Manual**: Drag the mouse in the preview window to create rectangular regions
   - **Automatic** (OCR version): The tool automatically detects and censors sensitive information

### Custom Detection Patterns

In the "Detection Patterns" area:
1. Enter pattern name (e.g., `my_pattern`)
2. Enter regular expression (e.g., `\bsecret_\w+\b`)
3. Click "Add"

### Clear Censoring Regions

- Click "Clear Manual Regions" to remove all manually added regions
- Auto-detected regions update dynamically based on OCR results

## Configuration

### Performance Optimization Recommendations

| Parameter | Recommended Value | Description |
|-----------|-------------------|-------------|
| **Frame Rate** | 5-10 FPS | Basic version can be higher, OCR version recommended 5-10 |
| **Blur Strength** | 51-71 | Higher values mean stronger blur, must be odd |
| **OCR Interval** | 2-3 seconds | OCR version only, shorter intervals mean more frequent detection but higher performance cost |

### Region Markers (OCR Version)

- **Green Border**: Manually added censoring regions
- **Red Border**: Automatically detected sensitive information regions

## OBS Integration

While this tool provides real-time preview, to use it in live streaming, we recommend:

### Method 1: Use OBS Window Capture

1. Run this tool and start monitoring
2. Add "Window Capture" source in OBS
3. Select this tool's preview window

### Method 2: Use Virtual Camera (Advanced)

Requires additional virtual camera software installation (e.g., OBS-VirtualCam or v4l2loopback)

## Technical Architecture

```
┌─────────────────────────────────────────┐
│         User Interface (Tkinter)        │
├─────────────────────────────────────────┤
│  Screen Capture (mss) → Image Processing (OpenCV) │
│         ↓                               │
│  Text Recognition (pytesseract) [Optional] │
│         ↓                               │
│  Sensitive Info Detection (Regex)       │
│         ↓                               │
│  Region Blurring (Gaussian Blur)        │
│         ↓                               │
│  Real-time Preview Display              │
└─────────────────────────────────────────┘
```

## FAQ

### Q: Tool running slowly?

**A**: 
- Lower frame rate setting (5 FPS is usually sufficient)
- Use basic version instead of OCR version
- Increase OCR detection interval (3-5 seconds)

### Q: OCR detection inaccurate?

**A**:
- Ensure tesseract is correctly installed
- Adjust OCR detection interval
- Consider manually adding fixed position censoring regions

### Q: How to save censored video?

**A**: This tool is primarily for real-time preview. To record:
- Use OBS to capture this tool's preview window
- Or use other screen recording software

### Q: Can it detect sensitive information in Chinese?

**A**: 
- Basic version: Can support through custom regular expressions
- OCR version: Requires Chinese language pack installation (tesseract-ocr-chi-sim)

## Security Notice

⚠️ **Important Reminder**:

1. This tool is an **auxiliary tool** and cannot guarantee 100% detection of all sensitive information
2. Before streaming, be sure to:
   - Manually check the preview screen
   - Turn off all notifications
   - Use browser incognito mode
   - Log in to all required accounts in advance
3. Recommended to use with other privacy protection measures (VPN, Git email hiding, etc.)

## License

This project is for learning and personal use only. Users are responsible for any consequences arising from the use of this tool.

## Contributing

Issues and Pull Requests are welcome!

## Changelog

### v1.0.0 (2026-01-11)
- ✨ Initial release
- ✅ Support basic and OCR enhanced versions
- ✅ Built-in 10+ sensitive information detection patterns
- ✅ Support custom regular expressions
- ✅ Real-time preview and logging

---

**Author**: Manus AI  
**Date**: January 11, 2026
