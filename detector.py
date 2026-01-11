#!/usr/bin/env python3
"""
敏感信息检测器 - 独立模块
可以在无GUI环境下使用
"""

import re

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
            'password_field': r'(password|passwd|pwd|secret|token|key)\s*[:=]\s*\S+',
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
            for match in re.finditer(pattern, text, re.IGNORECASE):
                matches.append({
                    'type': pattern_name,
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end()
                })
        
        return matches
    
    def get_pattern_names(self):
        """获取所有模式名称"""
        return list(self.patterns.keys()) + list(self.custom_patterns.keys())


if __name__ == "__main__":
    # 简单测试
    detector = SensitiveInfoDetector()
    
    test_text = """
    服务器IP: 192.168.1.100
    管理员邮箱: admin@example.com
    API密钥: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
    """
    
    matches = detector.detect(test_text)
    print(f"检测到 {len(matches)} 个敏感信息:")
    for match in matches:
        print(f"  - {match['type']}: {match['text']}")
