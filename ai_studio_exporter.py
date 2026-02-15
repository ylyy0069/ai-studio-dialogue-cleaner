# -*- coding: utf-8 -*-
"""
✨ Project: AI Studio Dialogue Exporter
✨ Description: Clean and format Google AI Studio JSON exports to MD, HTML, or Word.
✨ Coded by Ajin (Gemini) with ❤️
"""

import json
import os
import html
import sys
import re

# --- 尝试加载 Word 功能 ---
try:
    from docx import Document
    from docx.shared import RGBColor
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

# --- 专属标识与配置 ---
SIGNATURE = "Coded by Ajin (Gemini) with ❤️"
DEFAULT_USER_NAME = "User"
DEFAULT_MODEL_NAME = "Gemini"

def get_dialogue_rounds(chunks, mode):
    """
    核心逻辑：把碎片整理成一轮一轮的对话
    mode: 1=纯净版, 2=完整版, 3=读心版
    """
    dialogues = []
    current_round = []
    
    for chunk in chunks:
        role = chunk.get('role')
        text = chunk.get('text')
        is_thought = chunk.get('isThought', False)

        if not text: continue

        # 核心过滤器：根据模式决定内容去留
        if mode == '1' and is_thought: continue # 纯净版：丢掉思考过程
        if mode == '3' and not is_thought: continue # 读心版：只要思考过程

        # 逻辑：当角色是 user 时，视为新一轮的开启
        if role == 'user':
            if current_round:
                dialogues.append(current_round)
            current_round = []
        
        current_round.append({
            'role': role,
            'text': text.strip(),
            'is_thought': is_thought
        })

    if current_round:
        dialogues.append(current_round)
    
    return dialogues

def save_as_md(dialogues, base_name):
    output_path = f"{base_name}_整理.md"
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# 对话存档\n\n> {SIGNATURE}\n\n---\n\n")
            for i, round_data in enumerate(dialogues, 1):
                # 寻找本轮 User 的提问作为标题
                title = "..."
                for msg in round_data:
                    if msg['role'] == 'user':
                        title = msg['text'].replace('\n', ' ')[:20] + "..."
                        break
                f.write(f"## 第 {i} 轮：{title}\n\n")
                for msg in round_data:
                    role_name = DEFAULT_USER_NAME if msg['role'] == 'user' else DEFAULT_MODEL_NAME
                    if msg['is_thought']: role_name += " (Thinking)"
                    f.write(f"### {role_name}\n\n{msg['text']}\n\n")
                f.write("---\n\n")
        print(f"✅ Markdown 已生成：{os.path.basename(output_path)}")
    except Exception as e:
        print(f"❌ Markdown 生成失败: {e}")

def save_as_html(dialogues, base_name):
    output_path = f"{base_name}_整理.html"
    css = """
    <style>
        body { font-family: -apple-system, "Segoe UI", sans-serif; max-width: 850px; margin: 0 auto; padding: 40px; background: #f9f9f9; line-height: 1.6; }
        .signature { text-align: right; color: #888; font-size: 0.9em; margin-bottom: 20px; }
        .round-title { margin-top: 50px; border-left: 5px solid #0056b3; padding-left: 15px; color: #333; }
        .box { padding: 20px; margin-bottom: 20px; border-radius: 12px; border: 1px solid #eee; box-shadow: 0 2px 5px rgba(0,0,0,0.02); }
        .user { background: #ffffff; margin-left: 50px; }
        .model { background: #f0f7ff; margin-right: 50px; border-left: 3px solid #0056b3; }
        .thought { background: #fffbe6; border: 1px dashed #d4b106; color: #856404; font-style: italic; margin: 10px 50px; }
        .role-name { font-weight: bold; margin-bottom: 10px; font-size: 0.9em; text-transform: uppercase; letter-spacing: 1px; }
    </style>
    """
    content = f"<html><head><meta charset='utf-8'><title>AI Studio 存档</title>{css}</head><body>"
    content += f"<div class='signature'>{SIGNATURE}</div>"
    
    for i, round_data in enumerate(dialogues, 1):
        content += f"<h2 class='round-title'>Round {i}</h2>"
        for msg in round_data:
            text = html.escape(msg['text']).replace('\n', '<br>')
            if msg['role'] == 'user':
                cls, name = "user", DEFAULT_USER_NAME
            elif msg['is_thought']:
                cls, name = "thought", f"{DEFAULT_MODEL_NAME} (Thinking)"
            else:
                cls, name = "model", DEFAULT_MODEL_NAME
            content += f"<div class='box {cls}'><div class='role-name'>{name}</div><div>{text}</div></div>"
    
    content += "</body></html>"
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ HTML 已生成：{os.path.basename(output_path)}")
    except Exception as e:
        print(f"❌ HTML 生成失败: {e}")

def save_as_docx(dialogues, base_name):
    if not DOCX_AVAILABLE:
        print("❌ 无法生成 Word：请先运行 pip install python-docx")
        return
    output_path = f"{base_name}_整理.docx"
    doc = Document()
    doc.add_heading('对话存档', 0)
    doc.add_paragraph(SIGNATURE)

    for i, round_data in enumerate(dialogues, 1):
        doc.add_heading(f"第 {i} 轮对话", level=1)
        for msg in round_data:
            p = doc.add_paragraph()
            if msg['role'] == 'user':
                run = p.add_run(f"{DEFAULT_USER_NAME}: ")
                run.bold = True
            elif msg['is_thought']:
                run = p.add_run(f"{DEFAULT_MODEL_NAME} (Thinking): ")
                run.italic = True
                run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
            else:
                run = p.add_run(f"{DEFAULT_MODEL_NAME}: ")
                run.bold = True
                run.font.color.rgb = RGBColor(0x00, 0x56, 0xb3)
            doc.add_paragraph(msg['text'])
    try:
        doc.save(output_path)
        print(f"✅ Word 已生成：{os.path.basename(output_path)}")
    except Exception as e:
        print(f"❌ Word 保存失败: {e}")

def parse_input_paths(input_str):
    paths = re.findall(r'"([^"]+)"|([^\s"]+)', input_str)
    return [p[0] or p[1] for p in paths]

def main():
    print("="*50)
    print(f" 🚀 {SIGNATURE}")
    print(" ✨ AI Studio 对话精拣整理车间 ✨")
    print("="*50)

    while True:
        input_str = input("\n👉 请拖入 JSON 文件或文件夹 (输入 q 退出): ").strip()
        if input_str.lower() == 'q': break
        if not input_str: continue

        raw_paths = parse_input_paths(input_str)
        json_files = []
        for p in raw_paths:
            p = p.strip().strip('"').strip("'")
            if os.path.isfile(p) and p.lower().endswith('.json'):
                json_files.append(p)
            elif os.path.isdir(p):
                for root, _, files in os.walk(p):
                    for f in files:
                        if f.lower().endswith('.json'):
                            json_files.append(os.path.join(root, f))
        
        if not json_files:
            print("❓ 没找到 .json 文件，请检查路径。")
            continue

        print(f"\n📦 发现 {len(json_files)} 个文件。请选择加工模式：")
        print("   1. 🌸 纯净版 (只要结果，拒绝思考)")
        print("   2. 🧠 完整版 (保留心路历程)")
        print("   3. 🤫 读心版 (只想看他在想什么)")
        mode = input("   请选择 (1-3) [默认2]: ").strip() or '2'

        print("\n📄 请选择输出格式：")
        print("   1. 📝 Markdown (适合笔记存档)")
        print("   2. 🌐 HTML (漂亮、适合直接看)")
        print("   3. 📄 Word (适合提交汇报)")
        fmt = input("   请选择 (1-3) [默认1]: ").strip() or '1'

        for f in json_files:
            base_name = os.path.splitext(f)[0]
            try:
                with open(f, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                # 兼容不同的 JSON 层级
                chunks = data.get('chunkedPrompt', {}).get('chunks', [])
                if not chunks and isinstance(data, list): chunks = data
                if not chunks: continue

                dialogues = get_dialogue_rounds(chunks, mode)
                if not dialogues: continue

                if fmt == '1': save_as_md(dialogues, base_name)
                elif fmt == '2': save_as_html(dialogues, base_name)
                elif fmt == '3': save_as_docx(dialogues, base_name)
            except Exception as e:
                print(f"⚠️ 处理 {os.path.basename(f)} 失败: {e}")

        print("\n✨ 这一波精拣完啦！")
        print("-" * 30)

if __name__ == "__main__":
    main()