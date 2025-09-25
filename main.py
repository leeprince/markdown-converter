from flask import Flask, render_template, request, jsonify
import win32clipboard
import win32con
import html2text
import re
import sys

app = Flask(__name__)
converter = html2text.HTML2Text()
converter.ignore_links = True
converter.body_width = 0

# 修复：兼容旧版pywin32
try:
    CF_HTML = win32con.CF_HTML
except AttributeError:
    CF_HTML = 15  # CF_HTML的数值常量

def get_clipboard_html():
    try:
        win32clipboard.OpenClipboard()
        
        # 检查所有可用的剪贴板格式
        print("=== 剪贴板格式调试信息 ===")
        available_formats = []
        html_format_id = None
        
        # 枚举所有可用格式
        format_id = 0
        while True:
            format_id = win32clipboard.EnumClipboardFormats(format_id)
            if format_id == 0:
                break
            try:
                format_name = win32clipboard.GetClipboardFormatName(format_id)
                available_formats.append(f"{format_id}: {format_name}")
                # 查找HTML相关格式
                if "HTML" in format_name.upper():
                    html_format_id = format_id
                    print(f"\n>>>找到HTML格式: {format_id} - {format_name}")
            except:
                available_formats.append(f"{format_id}: (系统格式)")
        
        print(f"\n>>>可用格式: {available_formats}")
        print(f"\n>>>CF_HTML格式ID: {CF_HTML}")
        print(f"\n>>>CF_HTML是否可用: {win32clipboard.IsClipboardFormatAvailable(CF_HTML)}")
        
        # 优先尝试自定义HTML格式
        if html_format_id and win32clipboard.IsClipboardFormatAvailable(html_format_id):
            print(f"\n>>>尝试读取自定义HTML格式: {html_format_id}")
            try:
                html_data = win32clipboard.GetClipboardData(html_format_id)
                print(f"\n>>>自定义HTML数据类型: {type(html_data)}")
                print(f"\n>>>自定义HTML数据长度: {len(html_data) if html_data else 0}")
                
                if html_data:
                    # 如果是bytes，先解码
                    if isinstance(html_data, bytes):
                        try:
                            html_data = html_data.decode('utf-8')
                        except:
                            html_data = html_data.decode('utf-8', errors='ignore')
                    
                    print(f"\n>>>自定义HTML数据前1000字符: {repr(html_data[:1000])}")
                    
                    # 解析HTML格式头信息，提取Fragment内容
                    if "StartFragment" in html_data and "EndFragment" in html_data:
                        start_marker = "StartFragment:"
                        end_marker = "EndFragment:"
                        start_pos = html_data.find(start_marker)
                        end_pos = html_data.find(end_marker)
                        
                        if start_pos != -1 and end_pos != -1:
                            # 提取偏移量
                            start_offset_str = html_data[start_pos + len(start_marker):start_pos + len(start_marker) + 10].strip()
                            end_offset_str = html_data[end_pos + len(end_marker):end_pos + len(end_marker) + 10].strip()
                            
                            try:
                                start_offset = int(start_offset_str)
                                end_offset = int(end_offset_str)
                                actual_html = html_data[start_offset:end_offset]
                                print(f"\n>>>提取的Fragment HTML内容: {repr(actual_html[:200])}")
                                return actual_html
                            except ValueError as e:
                                print(f"\n>>>解析偏移量失败: {e}")
                    
                    # 如果没有Fragment标记，查找<!--StartFragment-->注释
                    if "<!--StartFragment-->" in html_data and "<!--EndFragment-->" in html_data:
                        start_comment = "<!--StartFragment-->"
                        end_comment = "<!--EndFragment-->"
                        start_pos = html_data.find(start_comment)
                        end_pos = html_data.find(end_comment)
                        
                        if start_pos != -1 and end_pos != -1:
                            actual_html = html_data[start_pos + len(start_comment):end_pos]
                            print(f"\n>>>通过注释提取的HTML内容: {repr(actual_html[:200])}")
                            return actual_html
                    
                    # 如果都没找到，返回整个HTML内容
                    return html_data
            except Exception as e:
                print(f"\n>>>读取自定义HTML格式失败: {e}")
        
        # 尝试标准CF_HTML格式
        if win32clipboard.IsClipboardFormatAvailable(CF_HTML):
            print("尝试读取标准CF_HTML格式")
            html_data = win32clipboard.GetClipboardData(CF_HTML)
            print(f"\n>>>CF_HTML数据类型: {type(html_data)}")
            print(f"\n>>>CF_HTML数据长度: {len(html_data) if html_data else 0}")
            
            if html_data:
                # 如果是bytes，先解码
                if isinstance(html_data, bytes):
                    try:
                        html_data = html_data.decode('utf-8')
                    except:
                        html_data = html_data.decode('utf-8', errors='ignore')
                
                print(f"\n>>>CF_HTML数据前500字符: {repr(html_data[:500])}")
                
                # 查找HTML内容
                if "StartHTML" in html_data and "EndHTML" in html_data:
                    start_marker = "StartHTML:"
                    end_marker = "EndHTML:"
                    start_pos = html_data.find(start_marker)
                    end_pos = html_data.find(end_marker)
                    
                    if start_pos != -1 and end_pos != -1:
                        start_offset = int(html_data[start_pos + len(start_marker):start_pos + len(start_marker) + 10].strip())
                        end_offset = int(html_data[end_pos + len(end_marker):end_pos + len(end_marker) + 10].strip())
                        actual_html = html_data[start_offset:end_offset]
                        print(f"\n>>>提取的HTML内容: {repr(actual_html[:200])}")
                        return actual_html
                else:
                    # 直接返回HTML数据
                    return html_data
        
        # 最后尝试Unicode文本作为备选
        if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
            unicode_data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            print(f"\n>>>Unicode文本数据: {repr(unicode_data[:200]) if unicode_data else 'None'}")
            
            # 如果Unicode文本包含HTML标签，也可以尝试转换
            if unicode_data and ('<' in unicode_data and '>' in unicode_data):
                print("Unicode文本中发现HTML标签，尝试作为HTML处理")
                return unicode_data
            
    except Exception as e:
        print(f"\n>>>读取剪贴板失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            win32clipboard.CloseClipboard()
        except:
            pass
    return None

def custom_html2text(html):
    print(f"\n>>>\n=== HTML转换处理 ===")
    print(f"\n>>>原始HTML前800字符: {repr(html[:800])}")
    
    # 第一步：彻底清理HTML头部信息
    cleaned_html = html
    
    # 1. 如果包含StartFragment标记，精确提取Fragment内容
    if "<!--StartFragment-->" in cleaned_html:
        start_pos = cleaned_html.find("<!--StartFragment-->")
        if start_pos != -1:
            # 从<!--StartFragment-->后开始提取
            cleaned_html = cleaned_html[start_pos + len("<!--StartFragment-->"):]
            print(f"\n>>>通过<!--StartFragment-->提取内容: {repr(cleaned_html[:200])}")
            
            # 如果还有<!--EndFragment-->，截取到结束位置
            if "<!--EndFragment-->" in cleaned_html:
                end_pos = cleaned_html.find("<!--EndFragment-->")
                if end_pos != -1:
                    cleaned_html = cleaned_html[:end_pos]
                    print(f"\n>>>截取到<!--EndFragment-->的内容: {repr(cleaned_html[:200])}")
    
    # 2. 如果仍然包含头部信息（以Version:开头），强制移除
    if 'Version:' in cleaned_html[:100]:  # 只检查前100字符
        print("检测到Version:开头，强制移除版本信息")
        lines = cleaned_html.split('\n')
        filtered_lines = []
        skip_version_block = True
        
        for line in lines:
            # 跳过版本信息行
            if skip_version_block:
                if any(keyword in line for keyword in ['Version:', 'StartHTML:', 'EndHTML:', 'StartFragment:', 'EndFragment:']):
                    continue
                elif line.strip() == '':
                    continue
                else:
                    skip_version_block = False
            
            if not skip_version_block:
                filtered_lines.append(line)
        
        cleaned_html = '\n'.join(filtered_lines)
        print(f"\n>>>强制移除版本信息后: {repr(cleaned_html[:200])}")
    
    print(f"\n>>>清理头部后的HTML前800字符: {repr(cleaned_html[:800])}")
    
    # 第二步：清理HTML内容并转换
    result_text = cleaned_html
    
    # 1. 先处理HTML实体编码
    import html as html_module
    result_text = html_module.unescape(result_text)
    
    # 2. 处理标题 - 先处理完整的标题（修复了正则表达式）
    print(f"\n>>>处理标题前: {repr(result_text[:500])}")
    
    # 查找所有标题标签
    title_matches = re.findall(r'<h([1-6])[^>]*>([^<]*?)</h\1>', result_text, flags=re.DOTALL)
    print(f"\n>>>找到的标题: {title_matches}")
    
    result_text = re.sub(r'<h([1-6])[^>]*>([^<]*?)</h\1>', lambda m: f'\n\n{"#" * int(m.group(1))} {m.group(2).strip()}\n\n' if m.group(2).strip() else '', result_text, flags=re.DOTALL)
    
    print(f"\n>>>处理标题后: {repr(result_text[:500])}")
    title_pattern = r'#{1,6}\s+[^\n]+'
    print(f"\n>>>查找所有Markdown标题: {re.findall(title_pattern, result_text)}")
    # 处理不完整的标题标签（可能由于截断导致）
    incomplete_titles = re.findall(r'<h[1-6][^>]*>[^<]*$', result_text)
    if incomplete_titles:
        print(f"\n>>>找到不完整的标题: {incomplete_titles}")
    
    result_text = re.sub(r'<h[1-6][^>]*>[^<]*$', '', result_text)  # 移除不完整的标题开始标签
    result_text = re.sub(r'^[^>]*</h[1-6]>', '', result_text)  # 移除不完整的标题结束标签
    
    # 3. 处理AI输出特有的标题类
    result_text = re.sub(r'<div[^>]*class="title"[^>]*>([^<]*)</div>', r'\n\n### \1\n\n', result_text)
    result_text = re.sub(r'<div[^>]*class="subtitle"[^>]*>([^<]*)</div>', r'\n\n## \1\n\n', result_text)
    
    # 4. 处理代码块 - 特别处理（修复了格式问题）
    def process_code_block(match):
        code_content = match.group(1)
        print(f"\n>>>代码块原始内容: {repr(code_content[:200])}")
        
        # 先解码HTML实体，但保持原始的空格和换行
        code_content = html_module.unescape(code_content)
        print(f"\n>>>解码实体后: {repr(code_content[:200])}")
        
        # 修复：更安全地处理代码块中的HTML标签
        # 只清理特定的HTML标签，完全避免误匹配代码中的<和>符号
        
        # 1. 先处理明确的HTML标签（这些不会与代码冲突）
        code_content = re.sub(r'<br[^>]*/?>', '\n', code_content)  # 换行标签
        code_content = re.sub(r'<hr[^>]*/?>', '\n---\n', code_content)  # 分隔线
        
        # 2. 处理内联格式标签（小心处理，避免误匹配）
        # 只匹配完整的标签，确保不会误匹配代码中的<和>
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
        # 使用负向前瞻，确保<后面跟着字母（HTML标签特征）
        code_content = re.sub(r'<[a-zA-Z][a-zA-Z0-9]*(?:\s+[^>]*)?>', '', code_content)
        code_content = re.sub(r'</[a-zA-Z][a-zA-Z0-9]*>', '', code_content)
        
        print(f"\n>>>清理标签后: {repr(code_content[:200])}")
        
        # 统一换行符
        code_content = re.sub(r'\r\n', '\n', code_content)
        code_content = re.sub(r'\r', '\n', code_content)
        
        # 按行分割并清理，但保持缩进
        lines = code_content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # 保持原始缩进，只移除行尾空格
            line = line.rstrip()
            cleaned_lines.append(line)
        
        # 移除开头和结尾的空行
        while cleaned_lines and not cleaned_lines[0].strip():
            cleaned_lines.pop(0)
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        if cleaned_lines:
            result = '\n\n```\n' + '\n'.join(cleaned_lines) + '\n```\n\n'
            print(f"\n>>>最终代码块: {repr(result[:200])}")
            return result
        else:
            return '\n\n```\n\n```\n\n'
    
    result_text = re.sub(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>', process_code_block, result_text, flags=re.DOTALL)
    result_text = re.sub(r'<code[^>]*>([^<]*)</code>', r'`\1`', result_text)
    
    # 处理链接中的图片标签（例如：<a href="..."><img src="..." alt="..."></a>）
    def process_linked_image(match):
        href = match.group(1)
        img_tag = match.group(2)
        
        print(f"\n>>>处理链接图片 - href: {repr(href)}, img: {repr(img_tag[:100])}")
        
        # 从img标签中提取属性
        src_match = re.search(r'src=["\']([^"\'>]+)["\']', img_tag)
        alt_match = re.search(r'alt=["\']([^"\'>]*)["\']', img_tag)
        title_match = re.search(r'title=["\']([^"\'>]*)["\']', img_tag)
        
        src = src_match.group(1) if src_match else ''
        alt = alt_match.group(1) if alt_match else ''
        title = title_match.group(1) if title_match else ''
        
        if src:
            # 构建带链接的Markdown图片
            if title:
                markdown_img = f'[![{alt}]({src} "{title}")]({href})'
            else:
                markdown_img = f'[![{alt}]({src})]({href})'
            
            print(f"\n>>>链接图片转换结果: {repr(markdown_img)}")
            return markdown_img
        else:
            return ''
    
    # 先处理链接中的图片（避免被后续处理干扰）
    result_text = re.sub(r'<a[^>]*href=["\']([^"\'>]+)["\'][^>]*>\s*(<img[^>]*>)\s*</a>', process_linked_image, result_text)
    
    # 处理普通链接
    result_text = re.sub(r'<a[^>]*href=["\']([^"\'>]+)["\'][^>]*>([^<]*)</a>', r'[\2](\1)', result_text)
    
    # 5. 处理图片标签
    def process_image(match):
        full_tag = match.group(0)
        print(f"\n>>>处理图片标签: {repr(full_tag[:200])}")
        
        # 提取src属性
        src_match = re.search(r'src=["\']([^"\'>]+)["\']', full_tag)
        src = src_match.group(1) if src_match else ''
        
        # 提取alt属性
        alt_match = re.search(r'alt=["\']([^"\'>]*)["\']', full_tag)
        alt = alt_match.group(1) if alt_match else ''
        
        # 提取title属性
        title_match = re.search(r'title=["\']([^"\'>]*)["\']', full_tag)
        title = title_match.group(1) if title_match else ''
        
        print(f"\n>>>图片属性 - src: {repr(src)}, alt: {repr(alt)}, title: {repr(title)}")
        
        # 构建Markdown图片语法
        if src:
            # 如果有title属性，使用完整语法
            if title:
                markdown_img = f'![{alt}]({src} "{title}")'
            else:
                markdown_img = f'![{alt}]({src})'
            
            print(f"\n>>>转换后的图片Markdown: {repr(markdown_img)}")
            return markdown_img
        else:
            print("图片没有src属性，跳过转换")
            return ''
    
    # 处理img标签 - 支持自闭合和非自闭合形式
    result_text = re.sub(r'<img[^>]*/?>', process_image, result_text)
    
    # 6. 处理其他元素
    result_text = re.sub(r'<strong[^>]*>([^<]*)</strong>', r'**\1**', result_text)
    result_text = re.sub(r'<b[^>]*>([^<]*)</b>', r'**\1**', result_text)
    result_text = re.sub(r'<em[^>]*>([^<]*)</em>', r'*\1*', result_text)
    result_text = re.sub(r'<i[^>]*>([^<]*)</i>', r'*\1*', result_text)
    result_text = re.sub(r'<br[^>]*/?>', '\n', result_text)
    
    # 6. 处理段落和div（避免重复处理标题）
    # 先单独处理包含Markdown标题的div标签，并保持标题和内容分离
    def handle_title_div(match):
        full_content = match.group(1)
        # 查找标题部分
        title_match = re.search(r'(#{1,6}\s+[^\n]+)', full_content)
        if title_match:
            title = title_match.group(1)
            # 移除标题部分，保留剩余内容
            remaining = full_content.replace(title, '').strip()
            if remaining:
                return title + '\n\n' + remaining + '\n\n'
            else:
                return title + '\n\n'
        return full_content + '\n\n'
    
    # 匹配包含标题的div
    result_text = re.sub(r'<div[^>]*>([^<]*?#{1,6}[^<]*?)</div>', handle_title_div, result_text, flags=re.DOTALL)
    
    # 处理其他普通div和p标签
    result_text = re.sub(r'<p[^>]*>([^<]*)</p>', r'\1\n\n', result_text)
    result_text = re.sub(r'<div[^>]*data-line="true"[^>]*>([^<]*)</div>', r'\1\n\n', result_text)
    result_text = re.sub(r'<div[^>]*>([^<]*)</div>', r'\1\n', result_text)
    
    title_pattern = r'#{1,6}\s+[^\n]+'
    print(f"\n>>>处理div后的Markdown标题: {re.findall(title_pattern, result_text)}")
    
    # 7. 处理列表
    result_text = re.sub(r'<ul[^>]*>', '', result_text)
    result_text = re.sub(r'</ul>', '\n', result_text)
    result_text = re.sub(r'<ol[^>]*>', '', result_text)
    result_text = re.sub(r'</ol>', '\n', result_text)
    result_text = re.sub(r'<li[^>]*>([^<]*)</li>', r'- \1\n', result_text)
    
    # 8. 移除所有剩余的HTML标签和注释
    result_text = re.sub(r'<!--.*?-->', '', result_text, flags=re.DOTALL)
    result_text = re.sub(r'<[^>]+>', '', result_text)
    
    print(f"\n>>>HTML预处理后前800字符: {repr(result_text[:800])}")
    
    # 第三步：最终清理和格式化
    # 1. 统一处理换行
    result_text = re.sub(r'\r\n', '\n', result_text)  # 统一换行符
    result_text = re.sub(r'\r', '\n', result_text)  # 处理单独的\r
    
    # 2. 清理空格和换行（保持代码块和标题的完整性）
    # 按行处理，但对标题和代码块要特别小心
    lines = result_text.split('\n')
    cleaned_lines = []
    in_code_block = False
    
    for line in lines:
        if line.strip() == '```':
            in_code_block = not in_code_block
            cleaned_lines.append(line)
        elif in_code_block:
            # 代码块内部，完全保持原样
            cleaned_lines.append(line)
        elif re.match(r'^#{1,6}\s+', line.strip()):
            # 标题行，保持完整，只去除行首行尾多余空格，但保持标题格式
            cleaned_line = line.strip()
            cleaned_lines.append(cleaned_line)
            print(f"\n>>>处理标题行: {repr(line)} -> {repr(cleaned_line)}")
        else:
            # 普通内容行，清理空格
            cleaned_line = re.sub(r'[ \t]+', ' ', line)  # 多个空格/tab合并
            cleaned_line = cleaned_line.strip()  # 去除行首行尾空格
            cleaned_lines.append(cleaned_line)
    
    result_text = '\n'.join(cleaned_lines)
    
    # 3. 处理多余换行
    result_text = re.sub(r'\n{3,}', '\n\n', result_text)  # 多个换行合并为双换行
    
    # 4. 只移除真正的空标题（只有#号没有内容的），避免误伤正常标题
    # 检查并记录处理前的标题情况
    title_pattern = r'#{1,6}\s+[^\n]+'
    titles_before = re.findall(title_pattern, result_text)
    print(f"\n>>>处理空标题前的所有标题: {titles_before}")
    
    # 只移除完全空的标题行（单独的#行或者只有空格的#行）
    result_text = re.sub(r'\n#+\s*\n', '\n', result_text)  # 移除中间的空标题行
    result_text = re.sub(r'^#+\s*\n', '', result_text)  # 移除开头的空标题行
    
    # 检查处理后的标题情况
    titles_after = re.findall(title_pattern, result_text)
    print(f"\n>>>处理空标题后的所有标题: {titles_after}")
    
    # 5. 最终清理
    result_text = result_text.strip()
    
    # 6. 确保标题和代码块前有适当的空行，但不要破坏已有的格式
    # 先分割成行，然后智能处理
    final_lines = result_text.split('\n')
    formatted_lines = []
    
    for i, line in enumerate(final_lines):
        stripped_line = line.strip()
        
        # 如果是标题行
        if re.match(r'^#{1,6}\s+', stripped_line):
            # 检查前面是否已经有空行
            if i > 0 and formatted_lines and formatted_lines[-1].strip() != '':
                # 前面不是空行，添加一个空行
                if len(formatted_lines) == 0 or formatted_lines[-1] != '':
                    formatted_lines.append('')
            formatted_lines.append(line)
        # 如果是代码块开始
        elif stripped_line == '```':
            # 检查前面是否已经有空行
            if i > 0 and formatted_lines and formatted_lines[-1].strip() != '':
                formatted_lines.append('')
            formatted_lines.append(line)
        else:
            formatted_lines.append(line)
    
    result_text = '\n'.join(formatted_lines)
    
    # 最后清理多余的连续空行
    result_text = re.sub(r'\n{3,}', '\n\n', result_text)
    result_text = result_text.strip()
    
    print(f"\n>>>最终Markdown结果前800字符: {repr(result_text[:800])}")
    
    return result_text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def convert():
    print("\n=== 开始转换请求 ===")
    
    html_content = get_clipboard_html()
    
    if not html_content:
        error_msg = '未找到HTML格式内容，请确保从AI输出复制内容'
        print(f"\n>>>错误: {error_msg}")
        return jsonify({'error': error_msg})
    
    print(f"\n>>>成功读取HTML内容，长度: {len(html_content)}")
    
    try:
        markdown_content = custom_html2text(html_content)
        print(f"\n>>>转换后的Markdown内容: {repr(markdown_content[:200])}")
        
        return jsonify({
            'markdown': markdown_content,
            'debug_info': f'HTML长度: {len(html_content)}, Markdown长度: {len(markdown_content)}'
        })
    except Exception as e:
        error_msg = f'转换失败: {str(e)}'
        print(f"\n>>>转换错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': error_msg})

if __name__ == '__main__':
    print("🚀 Markdown转换服务已启动（AI输出兼容版 - 一键自动转换）")
    print("👉 访问 http://localhost:8080 查看界面")
    print("⚠️ 从AI输出复制内容后，直接点击页面按钮即可自动转换")
    app.run(port=8080, debug=False)