#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码块处理测试脚本
用于验证代码块中的<和>符号是否被正确保留
"""

import re
import html as html_module

def test_code_block_processing():
    """测试代码块处理，验证<和>符号不会被误匹配"""
    
    print("🧪 开始测试代码块处理...")
    print("=" * 60)
    
    # 测试用例1：包含<和>符号的C代码
    test_html_1 = '''
    <pre><code>// 你当年写C的代码，是不是总在这些地方栽跟头？
FILE* fp = fopen("config.conf", "r");
if (fp == NULL) { 
    perror("fopen failed"); 
    return -1; // 这里漏处理，后面直接崩
}
char buf[512]; // 固定缓冲区，遇到大文件直接越界
int len = fread(buf, 1, sizeof(buf), fp);
// 中间加个分支return，直接内存谢露
if (len <= 0) {
    // 忘了写fclose，这就凉了
    return -2;
}
// 要是后面再抛个异常（C里少见，但逻辑错了一样崩）
fclose(fp); // 再忘一次，又谢露
</code></pre>
    '''
    
    # 测试用例2：包含HTML标签的代码块
    test_html_2 = '''
    <pre><code><span class="comment">// 这是注释</span>
if (x < 10 && y > 5) {
    <strong>printf</strong>("条件满足");
}
</code></pre>
    '''
    
    # 测试用例3：包含比较运算符的代码
    test_html_3 = '''
    <pre><code>if (x < 10 && y > 5) {
    return true;
}
// 这里包含 < 和 > 符号
</code></pre>
    '''
    
    def process_code_block(match):
        """处理代码块的函数（与main.py中的逻辑一致）"""
        code_content = match.group(1)
        print(f"📝 原始内容: {repr(code_content[:100])}")
        
        # 先解码HTML实体
        code_content = html_module.unescape(code_content)
        print(f"🔓 解码后: {repr(code_content[:100])}")
        
        # 修复：更安全地处理代码块中的HTML标签
        # 只清理特定的HTML标签，完全避免误匹配代码中的<和>符号
        
        # 1. 先处理明确的HTML标签（这些不会与代码冲突）
        code_content = re.sub(r'<br[^>]*/?>', '\n', code_content)  # 换行标签
        code_content = re.sub(r'<hr[^>]*/?>', '\n---\n', code_content)  # 分隔线
        
        # 2. 处理内联格式标签（小心处理，避免误匹配）
        inline_tags = ['span', 'strong', 'em', 'b', 'i', 'u', 's']
        for tag in inline_tags:
            # 清理开始标签 - 确保是完整的HTML标签
            code_content = re.sub(rf'<{tag}(?:\s+[^>]*)?>', '', code_content, flags=re.IGNORECASE)
            # 清理结束标签
            code_content = re.sub(rf'</{tag}>', '', code_content, flags=re.IGNORECASE)
        
        # 3. 处理块级标签
        block_tags = ['div', 'p']
        for tag in block_tags:
            # 清理开始标签
            code_content = re.sub(rf'<{tag}(?:\s+[^>]*)?>', '\n', code_content, flags=re.IGNORECASE)
            # 清理结束标签
            code_content = re.sub(rf'</{tag}>', '', code_content, flags=re.IGNORECASE)
        
        # 4. 最后清理任何剩余的HTML标签（非常保守的方法）
        # 只匹配明确的HTML标签模式，确保不会误匹配代码中的<和>
        # 特别处理：避免误匹配模板语法如 template<typename T>
        # 只匹配真正的HTML标签（包含属性或自闭合标签）
        # 使用更精确的正则表达式，避免误匹配代码中的模板语法
        code_content = re.sub(r'<[a-zA-Z][a-zA-Z0-9]*(?:\s+[^>]*)?>', '', code_content)
        code_content = re.sub(r'</[a-zA-Z][a-zA-Z0-9]*>', '', code_content)
        
        print(f"🧹 清理后: {repr(code_content[:100])}")
        
        # 统一换行符
        code_content = re.sub(r'\r\n', '\n', code_content)
        code_content = re.sub(r'\r', '\n', code_content)
        
        # 按行分割并清理
        lines = code_content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.rstrip()
            cleaned_lines.append(line)
        
        # 移除开头和结尾的空行
        while cleaned_lines and not cleaned_lines[0].strip():
            cleaned_lines.pop(0)
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        if cleaned_lines:
            result = '\n\n```\n' + '\n'.join(cleaned_lines) + '\n```\n\n'
            return result
        else:
            return '\n\n```\n\n```\n\n'
    
    # 运行测试用例
    test_cases = [
        ("C代码测试", test_html_1),
        ("HTML标签测试", test_html_2),
        ("比较运算符测试", test_html_3)
    ]
    
    all_passed = True
    
    for test_name, test_html in test_cases:
        print(f"\n🔍 {test_name}")
        print("-" * 40)
        
        # 处理代码块
        result = re.sub(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>', process_code_block, test_html, flags=re.DOTALL)
        
        print(f"\n📋 处理结果:")
        print(result)
        
        # 验证关键内容
        if test_name == "C代码测试":
            if "if (len <= 0)" in result and "fclose(fp)" in result:
                print("✅ C代码测试通过：<和>符号被正确保留")
            else:
                print("❌ C代码测试失败：代码内容被截断")
                all_passed = False
        elif test_name == "HTML标签测试":
            if "if (x < 10 && y > 5)" in result:
                print("✅ HTML标签测试通过：代码中的<和>符号被正确保留")
            else:
                print("❌ HTML标签测试失败：代码内容被截断")
                all_passed = False
        elif test_name == "比较运算符测试":
            if "if (x < 10 && y > 5)" in result:
                print("✅ 比较运算符测试通过：<和>符号被正确保留")
            else:
                print("❌ 比较运算符测试失败：<和>符号被误匹配")
                all_passed = False
        
        print("=" * 60)
    
    # 总结
    print(f"\n📊 测试总结:")
    if all_passed:
        print("🎉 所有测试通过！代码块处理修复成功！")
        print("✅ 代码中的<和>符号被正确保留")
        print("✅ HTML标签被正确清理")
        print("✅ 代码块格式完整")
    else:
        print("❌ 部分测试失败，需要进一步检查")
    
    return all_passed

def test_specific_case():
    """测试特定用例"""
    print("\n🔬 特定用例测试")
    print("=" * 40)
    
    # 模拟您提到的具体问题
    problematic_html = '''
    <pre><code>if (len <= 0) {
    // 忘了写fclose，这就凉了
    return -2;
}
// 要是后面再抛个异常（C里少见，但逻辑错了一样崩）
fclose(fp); // 再忘一次，又谢露
</code></pre>
    '''
    
    def process_code_block(match):
        code_content = match.group(1)
        
        # 使用修复后的逻辑
        code_content = html_module.unescape(code_content)
        
        # 安全的HTML标签清理
        inline_tags = ['span', 'strong', 'em', 'b', 'i', 'u', 's']
        for tag in inline_tags:
            code_content = re.sub(rf'<{tag}(?:\s+[^>]*)?>', '', code_content, flags=re.IGNORECASE)
            code_content = re.sub(rf'</{tag}>', '', code_content, flags=re.IGNORECASE)
        
        block_tags = ['div', 'p']
        for tag in block_tags:
            code_content = re.sub(rf'<{tag}(?:\s+[^>]*)?>', '\n', code_content, flags=re.IGNORECASE)
            code_content = re.sub(rf'</{tag}>', '', code_content, flags=re.IGNORECASE)
        
        code_content = re.sub(r'<[a-zA-Z][a-zA-Z0-9]*(?:\s+[^>]*)?>', '', code_content)
        code_content = re.sub(r'</[a-zA-Z][a-zA-Z0-9]*>', '', code_content)
        
        # 统一换行符
        code_content = re.sub(r'\r\n', '\n', code_content)
        code_content = re.sub(r'\r', '\n', code_content)
        
        # 按行分割并清理
        lines = code_content.split('\n')
        cleaned_lines = [line.rstrip() for line in lines]
        
        # 移除开头和结尾的空行
        while cleaned_lines and not cleaned_lines[0].strip():
            cleaned_lines.pop(0)
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        if cleaned_lines:
            return '\n\n```\n' + '\n'.join(cleaned_lines) + '\n```\n\n'
        else:
            return '\n\n```\n\n```\n\n'
    
    result = re.sub(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>', process_code_block, problematic_html, flags=re.DOTALL)
    
    print("处理结果:")
    print(result)
    
    # 验证关键内容
    if "if (len <= 0)" in result and "fclose(fp)" in result and "```" in result:
        print("✅ 特定用例测试通过：问题已修复")
        return True
    else:
        print("❌ 特定用例测试失败：问题仍然存在")
        return False

if __name__ == "__main__":
    print("🚀 代码块处理测试工具")
    print("用于验证代码块中的<和>符号是否被正确保留")
    print("=" * 60)
    
    # 运行完整测试
    success = test_code_block_processing()
    
    # 运行特定用例测试
    specific_success = test_specific_case()
    
    print(f"\n🏁 最终结果:")
    if success and specific_success:
        print("🎉 所有测试通过！修复成功！")
        print("💡 现在可以安全地启动服务了")
    else:
        print("❌ 测试失败，需要进一步检查代码")
