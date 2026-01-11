#!/usr/bin/env python3
"""
测试敏感信息检测器
"""

from detector import SensitiveInfoDetector

def test_detector():
    """测试检测器功能"""
    detector = SensitiveInfoDetector()
    
    # 测试文本
    test_cases = [
        ("IP地址测试: 192.168.1.1 和 10.0.0.1", "ip_address", 2),
        ("邮箱测试: user@example.com 和 admin@test.org", "email", 2),
        ("API密钥: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8", "api_key", 1),
        ("JWT: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U", "jwt_token", 1),
        ("AWS密钥: AKIAIOSFODNN7EXAMPLE", "aws_key", 1),
        ("GitHub令牌: ghp_1234567890abcdefghijklmnopqrstuvwxyz", "github_token", 1),
        ("密码字段: password=mySecretPass123", "password_field", 1),
    ]
    
    print("=" * 70)
    print("敏感信息检测器测试")
    print("=" * 70)
    
    total_tests = len(test_cases)
    passed_tests = 0
    
    for i, (text, expected_type, expected_count) in enumerate(test_cases, 1):
        print(f"\n测试 {i}/{total_tests}:")
        print(f"文本: {text[:60]}...")
        print(f"期望类型: {expected_type}, 期望数量: {expected_count}")
        
        matches = detector.detect(text)
        
        # 过滤出期望类型的匹配
        type_matches = [m for m in matches if m['type'] == expected_type]
        
        if len(type_matches) == expected_count:
            print(f"✓ 通过 - 检测到 {len(type_matches)} 个 {expected_type}")
            for match in type_matches:
                print(f"    内容: {match['text']}")
            passed_tests += 1
        else:
            print(f"✗ 失败 - 期望 {expected_count} 个，实际检测到 {len(type_matches)} 个")
            if matches:
                print(f"  所有匹配:")
                for match in matches:
                    print(f"    - {match['type']}: {match['text']}")
    
    print("\n" + "=" * 70)
    print(f"测试结果: {passed_tests}/{total_tests} 通过 ({passed_tests/total_tests*100:.1f}%)")
    print("=" * 70)
    
    # 测试自定义模式
    print("\n" + "=" * 70)
    print("测试自定义模式功能")
    print("=" * 70)
    
    custom_tests_passed = 0
    custom_tests_total = 2
    
    # 测试1: 添加自定义模式
    print("\n测试 1: 添加自定义模式")
    success = detector.add_custom_pattern("test_pattern", r"\bTEST_\w+")
    if success:
        print("✓ 成功添加自定义模式")
        custom_tests_passed += 1
    else:
        print("✗ 添加自定义模式失败")
    
    # 测试2: 使用自定义模式检测
    print("\n测试 2: 使用自定义模式检测")
    test_text = "这是一个测试: TEST_SECRET_KEY_123 和 TEST_API_TOKEN"
    matches = detector.detect(test_text)
    custom_matches = [m for m in matches if m['type'] == 'test_pattern']
    
    if len(custom_matches) == 2:
        print(f"✓ 自定义模式检测成功，找到 {len(custom_matches)} 个匹配:")
        for match in custom_matches:
            print(f"    - {match['text']}")
        custom_tests_passed += 1
    else:
        print(f"✗ 自定义模式检测失败，期望2个，实际{len(custom_matches)}个")
    
    print("\n" + "=" * 70)
    print(f"自定义模式测试: {custom_tests_passed}/{custom_tests_total} 通过")
    print("=" * 70)
    
    # 总结
    print("\n" + "=" * 70)
    print("总体测试结果")
    print("=" * 70)
    total_all = total_tests + custom_tests_total
    passed_all = passed_tests + custom_tests_passed
    print(f"总计: {passed_all}/{total_all} 通过 ({passed_all/total_all*100:.1f}%)")
    
    if passed_all == total_all:
        print("\n🎉 所有测试通过！检测器工作正常。")
    else:
        print(f"\n⚠️  有 {total_all - passed_all} 个测试失败，请检查。")
    
    print("=" * 70)

if __name__ == "__main__":
    test_detector()
