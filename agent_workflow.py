import requests
import json
import os

API_BASE = "http://localhost:8000"

def run_workflow():
    print("🚀 启动数据拉取工作流...")
    try:
        # Request backend to fetch emails
        response = requests.get(f"{API_BASE}/api/fetch-raw?days_back=1")
        response.raise_for_status()
        data = response.json()
        print(f"✅ 成功提取邮件数据: {data['message']}")
        print(f"📁 数据已缓存至: {data['cache_file']}")
        
        prompt = """
========================================================================
🔔 Antigravity 自动化任务指令 🔔

请读取本地文件 D:\\app\\InfoIngestSys\\data\\raw_emails.json 中的邮件数据。
执行以下任务：
1. 信息提取与去重：提取出核心信息，并根据相似度去除重复的新闻或消息。
2. 中文总结分类：将内容全面总结为中文，并以清晰的重点列表呈现。
3. 生成并覆盖 HTML：直接生成一个极具设计感的现代暗色玻璃拟物风格的前端页面，
   采用列表/表格形式，包含以下列：
   - 信源 (Source)：Gmail/Outlook 的发件来源，配以精美徽章。
   - 发件人 (Sender)：显示发件人名称与邮箱地址。
   - 重点消息 (Key Messages)：全量总结该邮件正文的重点消息（以中文 bullet points 列表呈现，去除冗余的"时间"与"邮件标题"列）。
   
   页面需包含以下交互：
   - 行点击事件：点击行时触发已读视觉效果（通过 class 和 localStorage 持久化记录），
     同时通过 fetch/XHR 向 `http://localhost:8000/api/track` POST 一个 JSON { id, source, title, url }。
   - 顶部控制栏：提供一个日期选择器和一个"删除选中日期邮件"的按钮，
     点击时请求 POST `http://localhost:8000/api/delete-emails`，body { date: "YYYY/MM/DD" }。

生成的 HTML 必须覆盖保存到本地映射目录：D:\\app\\InfoIngestSys\\data\\index.html。
请立刻开始执行此处理任务！
========================================================================
"""
        print(prompt)
    except Exception as e:
        print(f"❌ 工作流执行失败: {e}")
        print("请确保 Docker 容器或本地 FastAPI 后端已启动。")

if __name__ == "__main__":
    run_workflow()
