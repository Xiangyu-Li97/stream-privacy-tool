#!/usr/bin/env python3
"""
直播打码工具使用示例
演示如何在代码中使用检测器
"""

from detector import SensitiveInfoDetector
import cv2
import numpy as np

def create_demo_image():
    """创建一个包含敏感信息的演示图像"""
    # 创建白色背景
    img = np.ones((600, 800, 3), dtype=np.uint8) * 255
    
    # 添加一些文本（模拟屏幕内容）
    font = cv2.FONT_HERSHEY_SIMPLEX
    
    texts = [
        ("服务器配置", (50, 50), 1.0, (0, 0, 0), 2),
        ("IP地址: 192.168.1.100", (50, 100), 0.7, (0, 0, 255), 2),
        ("管理员: admin@example.com", (50, 150), 0.7, (0, 0, 255), 2),
        ("API密钥: sk_test_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6", (50, 200), 0.6, (0, 0, 255), 1),
        ("", (50, 250), 0.7, (0, 0, 0), 2),
        ("数据库连接", (50, 300), 1.0, (0, 0, 0), 2),
        ("主机: db.internal.com", (50, 350), 0.7, (0, 100, 0), 2),
        ("端口: 5432", (50, 400), 0.7, (0, 100, 0), 2),
        ("", (50, 450), 0.7, (0, 0, 0), 2),
        ("注意: 这些是敏感信息!", (50, 500), 0.8, (255, 0, 0), 2),
    ]
    
    for text, pos, scale, color, thickness in texts:
        if text:
            cv2.putText(img, text, pos, font, scale, color, thickness)
    
    return img

def apply_blur_to_regions(image, regions, blur_strength=51):
    """对指定区域应用模糊效果"""
    result = image.copy()
    
    for x, y, w, h in regions:
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(image.shape[1], x + w), min(image.shape[0], y + h)
        
        if x2 > x1 and y2 > y1:
            roi = result[y1:y2, x1:x2]
            blurred = cv2.GaussianBlur(roi, (blur_strength, blur_strength), 0)
            result[y1:y2, x1:x2] = blurred
            
            # 添加边框标记
            cv2.rectangle(result, (x1, y1), (x2, y2), (0, 0, 255), 2)
    
    return result

def main():
    """主函数"""
    print("=" * 70)
    print("直播打码工具 - 使用示例")
    print("=" * 70)
    
    # 1. 创建检测器
    print("\n1. 初始化敏感信息检测器...")
    detector = SensitiveInfoDetector()
    print(f"   ✓ 已加载 {len(detector.patterns)} 个内置检测模式")
    
    # 2. 创建演示图像
    print("\n2. 创建包含敏感信息的演示图像...")
    demo_image = create_demo_image()
    print("   ✓ 演示图像已创建 (800x600)")
    
    # 3. 模拟文本内容（实际应用中可以使用OCR）
    print("\n3. 检测敏感信息...")
    text_content = """
    服务器配置
    IP地址: 192.168.1.100
    管理员: admin@example.com
    API密钥: sk_test_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
    数据库连接
    主机: db.internal.com
    端口: 5432
    """
    
    matches = detector.detect(text_content)
    print(f"   ✓ 检测到 {len(matches)} 个敏感信息:")
    
    for i, match in enumerate(matches, 1):
        print(f"      {i}. {match['type']}: {match['text']}")
    
    # 4. 定义需要打码的区域（基于文本位置）
    print("\n4. 标记需要打码的区域...")
    blur_regions = [
        (200, 80, 200, 30),   # IP地址
        (200, 130, 250, 30),  # 邮箱
        (200, 180, 500, 30),  # API密钥
    ]
    print(f"   ✓ 已标记 {len(blur_regions)} 个区域")
    
    # 5. 应用打码效果
    print("\n5. 应用打码效果...")
    blurred_image = apply_blur_to_regions(demo_image, blur_regions)
    print("   ✓ 打码完成")
    
    # 6. 保存结果
    print("\n6. 保存结果图像...")
    cv2.imwrite('/home/ubuntu/stream_privacy_tool/demo_original.png', demo_image)
    cv2.imwrite('/home/ubuntu/stream_privacy_tool/demo_blurred.png', blurred_image)
    print("   ✓ 已保存:")
    print("      - demo_original.png (原始图像)")
    print("      - demo_blurred.png (打码后图像)")
    
    # 7. 演示自定义模式
    print("\n7. 演示自定义检测模式...")
    detector.add_custom_pattern("internal_host", r'\b\w+\.internal\.com\b')
    custom_matches = detector.detect(text_content)
    custom_only = [m for m in custom_matches if m['type'] == 'internal_host']
    
    if custom_only:
        print(f"   ✓ 自定义模式检测到: {custom_only[0]['text']}")
    
    print("\n" + "=" * 70)
    print("示例完成！")
    print("=" * 70)
    print("\n💡 提示:")
    print("   - 查看生成的图像文件了解打码效果")
    print("   - 在实际应用中，可以使用OCR自动提取屏幕文本")
    print("   - 运行 'python3 stream_censor.py' 启动完整的GUI工具")
    print("=" * 70)

if __name__ == "__main__":
    main()
