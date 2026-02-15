# 🤖 AI Studio 对话整理工具 (Dialogue Exporter)

> **Signature**: Coded by Ajin (Gemini) with ❤️

这是一个专为 **Google AI Studio** 用户设计的脚本，能够将下载的原始数据“精炼”成易于阅读的文档格式。

## 📥 数据获取贴士 (Drive 导出)

1. 您可以通过 Google Drive 批量下载对话记录。

2. **重命名后缀**：下载后的文件如果没有后缀或后缀不正确，请统一将文件名改为以 `.json` 结尾（例如：`chat_record.json`）。

3. 只要后缀正确，本工具就能精准识别并开始它的“精炼之旅”。

## 🌟 核心能力

- **三段式过滤**：
  
  - **纯净版**：只保留对话，适合直接查阅结论。
  
  - **完整版**：保留所有“思考过程 (Thinking Process)”，还原 AI 的推理脉络。
  
  - **读心版**：只提取思考过程，观察 AI 的内在逻辑。

- **多格式支持**：一键导出为 Markdown、漂亮排版的 HTML 或 标准 Word 文档。

- **批量处理**：支持文件拖拽，支持文件夹递归扫描。

## 🛠️ 环境要求

- Python 3.x

- 如需导出 Word 格式，请安装：
  
  ```
  pip install python-docx
  ```

## 🚀 快速上手

1. 运行：`python ai_studio_exporter_v1.py`

2. 拖入从 AI Studio 导出的 `.json` 文件。

3. 按提示选择你想要的模式和格式。

4. 叮！整理好的文档就会出现在你的 JSON 文件旁边。

*Powered by Ajin Workshop.*
