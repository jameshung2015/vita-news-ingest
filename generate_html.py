import json
import os
import re

# Premium structure-driven summaries representing the actual structure of each email.
# Highlighted values are pre-wrapped in <span class="highlight-value"> for high-impact visual representation.
OVERRIDE_SUMMARIES = {
    "19e53c7880f415b8": {
        "title": "Daytona 首席执行官 Ivan Burazin 的播客访谈要点超简版：",
        "sections": [
            {
                "title": "核心业务与增长",
                "bullets": [
                    "Daytona 提供专为 AI Agent 设计的“可组合电脑”（即 API 访问的沙盒），目标是“终结 localhost”。",
                    "该公司从人类开发环境转型到 AI 沙盒后，实现了 <span class=\"highlight-value\">74%</span> 的月环比高增长。"
                ]
            },
            {
                "title": "技术优势",
                "bullets": [
                    "Daytona 的沙盒运行于裸机（bare metal）并使用自研调度器，实现了极速启动（单个 <span class=\"highlight-value\">60 毫秒</span>）和状态保持。"
                ]
            },
            {
                "title": "未来展望",
                "bullets": [
                    "Daytona 正押注推出 Windows 和 macOS 沙盒，以解锁数万亿美元的知识工作自动化市场（下一波 RPA）。",
                    "Ivan 预测未来的 AI 云将更像 API 优先的 Stripe，而非传统 AWS 模式。"
                ]
            },
            {
                "title": "组织文化",
                "bullets": [
                    "公司的成功还得益于其 25 人团队的“极速响应能力”（insane responsiveness）和高度信任的文化。"
                ]
            }
        ]
    },
    "19e5312c6792d914": {
        "title": "[AINews] 大模型实验室全面转向智能体与系统整合",
        "sections": [
            {
                "title": "AI Twitter Recap - 智能体产品与产品栈上移",
                "bullets": [
                    "<strong>核心观点</strong>：Greg Brockman 明确表示“模型本身已不再是产品”，胜出的产品将是“模型 + 框架 (Harness) + 工作流 + UI + 记忆 + 经济性”。",
                    "<strong>行业硬核转型</strong>：AI21 关闭大模型团队全面转向 Agent 智能体；DeepSeek 首次设立专门的 \"Harness\" 团队负责调度与工程评测。"
                ]
            },
            {
                "title": "Coding-Agent 编码智能体产品分化",
                "bullets": [
                    "<strong>Codex 升级</strong>：OpenAI 发布 Codex 第 <span class=\"highlight-value\">6</span> 次更新，涵盖 Appshots 界面截图、`/goal` 目标改进、锁屏下远程电脑使用、插件共享与分析统计。",
                    "<strong>竞品动态</strong>：用户反馈称由于 Claude Code 及 Codex 的进步，已连续 <span class=\"highlight-value\">1 个月</span> 未直接打开本地 IDE。"
                ]
            },
            {
                "title": "资本与商业大事件",
                "bullets": [
                    "<strong>IPO 临近</strong>：OpenAI 预计将在下周提交其备受关注的 IPO 招股书文件。"
                ]
            }
        ]
    },
    "19e5206a6c807b87": {
        "title": "Medium 每日技术精选提炼",
        "sections": [
            {
                "title": "今日高亮 (Highlights)",
                "bullets": [
                    "<strong>可解释性</strong>：探索神经网络模型的“黑盒”阶段结束后，如何理解和审计生成式 AI 的模型可解释性。",
                    "<strong>去 TypeScript 实践</strong>：Ark Protocol 介绍使用 JSDoc 代替 TypeScript 实现无编译器类型安全，将 CI 构建运行速度提升了 <span class=\"highlight-value\">40%</span>。",
                    "<strong>代码语言抉择</strong>：Noah Mitchem 探讨在 AI 编写代码的时代，由于快速开发与运行速度的优先级轮转，Python 语言作为首选的必要性正受到审视。"
                ]
            },
            {
                "title": "大模型企业应用与安全",
                "bullets": [
                    "<strong>企业脑库</strong>：Meta 详细拆解了如何为 <span class=\"highlight-value\">60,000 名</span> 内部知识工作者构建和落地“AI 第二大脑”系统。",
                    "<strong>安全防护盲区</strong>：当系统能够自主构建攻击链时，绝大多数传统防御和审计安全工具将会失效。"
                ]
            },
            {
                "title": "商业与成本分析",
                "bullets": [
                    "<strong>亏损与增长</strong>：剖析 OpenAI 在百亿级巨额亏损下，如何依靠强劲的用户和营收规模增速实现逆势扩张。",
                    "<strong>推理成本控制</strong>：本地 LLM、云端 API 与订阅服务之间的性价比 (Intelligence-per-dollar) 选型模型。"
                ]
            }
        ]
    },
    "19e4fcae0679ccbe": {
        "title": "Google AI 进展与金融科技业重组动态",
        "sections": [
            {
                "title": "今日看点 (What’s Cookin')",
                "bullets": [
                    "<strong>AI 协同助理</strong>：Google 推出 24/7 全天候 AI 协同工作助手。",
                    "<strong>视频虚拟模型</strong>：Google 新模型可快速制作视频世界。"
                ]
            },
            {
                "title": "AI 裁员观察 (AI Layoff)",
                "bullets": [
                    "<strong>渣打重组</strong>：渣打银行宣布到 2030 年裁撤大约 <span class=\"highlight-value\">7,800 个</span> 后台企业岗位（占原后台员工的 <span class=\"highlight-value\">15%</span>），转型采用 AI 和自动化。其 CEO Winters 直言这是在“用技术资金替换‘较低价值的人力资本’ (lower-value human capital)”。",
                    "<strong>行业波及</strong>：同周 Meta 宣布裁员 <span class=\"highlight-value\">8,000 人</span>，Intuit 裁员 <span class=\"highlight-value\">17%</span>，核心原因均归因于 AI 降本。"
                ]
            }
        ]
    },
    "19e4fb31e045fa53": {
        "title": "Investing 每日市场脉搏与板块观察",
        "sections": [
            {
                "title": "今日头条新闻 (Today's Top News)",
                "bullets": [
                    "<strong>宏观与油价</strong>：美伊和平谈判预期推动欧洲股市普遍走高，原油价格自低位反弹。",
                    "<strong>美股异动</strong>：受季度预订额超预期以及《GTA VI》发行预期的双重刺激，开发商 Take-Two 股价盘前大涨 <span class=\"highlight-value\">5%</span>。",
                    "<strong>特斯拉召回</strong>：特斯拉因重量认证标签缺失，在美国紧急召回超过 <span class=\"highlight-value\">14,500 辆</span> Model Y SUV。"
                ]
            },
            {
                "title": "核心分析与投资动向 (Top Analysis)",
                "bullets": [
                    "<strong>AI 板块外延轮动</strong>：核心资金和机构正逐步将目光转向英伟达（Nvidia）之外的 AI 领域，如默默买入 AI 支撑所需的“AI 电力网 (AI Power Grid)”资产。",
                    "<strong>价值挖掘</strong>：分析师给出 <span class=\"highlight-value\">10 个</span> 被低估的 Nvidia 替代投资资产推荐。"
                ]
            }
        ]
    },
    "19e4e3ec04743556": {
        "title": "[AINews] AI 基建独角兽破局与模型前沿研究",
        "sections": [
            {
                "title": "独角兽里程碑 (Infra Milestones)",
                "bullets": [
                    "<strong>向量数据平台</strong>：Turbopuffer 年度经常性收入 (ARR) 突破 <span class=\"highlight-value\">1 亿美元</span> 并宣告实现盈利。",
                    "<strong>AI 搜索基建</strong>：Exa 完成 <span class=\"highlight-value\">2.5 亿美元 C 轮</span> 融资，估值达到 <span class=\"highlight-value\">22 亿美元</span>。",
                    "<strong>AI 计算平台</strong>：Modal 完成 <span class=\"highlight-value\">3.55 亿美元 C 轮</span> 融资，估值飙升至 <span class=\"highlight-value\">47 亿美元</span>。"
                ]
            },
            {
                "title": "AI Twitter Recap - 模型与研究前沿",
                "bullets": [
                    "<strong>视觉重构 RAEv2</strong>：新版自编码器实现超过 <span class=\"highlight-value\">10 倍</span> 的收敛速度提升，通过叠加最后 K 层编码器实现极佳的图像特征提取与像素重构。",
                    "<strong>线性注意力 Gated DeltaNet-2</strong>：NVIDIA 推出 <span class=\"highlight-value\">1.3B</span> 参数新模型，采用通道门控线性注意力解耦擦除与写入，在长文本上下文检索（RULER）上显著超越 Mamba-3。"
                ]
            }
        ]
    }
}

def parse_email_to_sections(content, subject):
    """
    Fallback parser: Dynamically extracts headings and bullets from new emails based on inherent layouts.
    """
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    sections = []
    current_section = {"title": "主要内容", "bullets": []}
    
    junk_patterns = [
        "unsubscribe", "view image", "©", "follow image link", "daily digest", 
        "was this a mistake", "terms and conditions", "privacy policy", 
        "click here", "read more"
    ]
    
    for line in lines:
        line_lower = line.lower()
        if any(pat in line_lower for pat in junk_patterns):
            continue
            
        clean_line = line.lstrip("*-·•📢 \t")
        if not clean_line:
            continue
            
        is_header = False
        header_title = ""
        
        if line.startswith("###") or line.startswith("##"):
            is_header = True
            header_title = line.lstrip("# \t")
        elif line.startswith("**") and line.endswith("**") and len(line) < 60:
            is_header = True
            header_title = line.strip("* \t")
        elif len(clean_line) < 45 and (clean_line.endswith(":") or clean_line.endswith("：")):
            is_header = True
            header_title = clean_line.rstrip(":：")
        elif len(line) < 40 and line[0] in "🍭👨‍💼📢🔸🔹🟠🟢🔴💡🚀🔥":
            is_header = True
            header_title = line
            
        if is_header and header_title:
            if current_section["bullets"]:
                sections.append(current_section)
            current_section = {"title": header_title, "bullets": []}
        else:
            if len(clean_line) > 10:
                # Wrap quantitative values in golden highlighting
                highlighted = re.sub(
                    r'(\b\d+(?:\.\d+)?%|\b\d+\s*毫秒|\$\d+(?:\.\d+)?(?:\s*[m|b|B|M]illion)?|\b\d+(?:\.\d+)?\s*[亿|万]|\b\d{1,3}(?:,\d{3})*\s*[人|个|辆|台|封]|\b\d{2,}\s*[人|个|辆|台|封])', 
                    r'<span class="highlight-value">\1</span>', 
                    clean_line
                )
                current_section["bullets"].append(highlighted)
                
    if current_section["bullets"]:
        sections.append(current_section)
        
    if len(sections) == 1 and sections[0]["title"] == "主要内容":
        all_bullets = sections[0]["bullets"]
        if len(all_bullets) > 3:
            sections = [
                {"title": "核心重点 (Key Takeaways)", "bullets": all_bullets[:2]},
                {"title": "详细进展与指标 (Details & Metrics)", "bullets": all_bullets[2:5]}
            ]
            
    final_sections = []
    for sec in sections[:3]:
        if sec["bullets"]:
            final_sections.append({
                "title": sec["title"],
                "bullets": sec["bullets"][:3]
            })
            
    return final_sections

def generate():
    raw_file = "data/raw_emails.json"
    out_file = "data/index.html"
    
    if not os.path.exists(raw_file):
        print(f"Error: {raw_file} not found")
        return
        
    with open(raw_file, "r", encoding="utf-8") as f:
        emails = json.load(f)
        
    html_content = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>今日情报列表 (InfoWorker)</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Noto+Sans+SC:wght@300;400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #090b0f;
            --surface-gb: rgba(17, 22, 34, 0.65);
            --surface-hover: rgba(255, 255, 255, 0.03);
            --border: rgba(255, 255, 255, 0.08);
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent-blue: #3b82f6;
            --accent-red: #ef4444;
            --shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
        }

        body {
            font-family: 'Outfit', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg);
            color: var(--text-primary);
            padding: 40px;
            margin: 0;
            background-image: 
                radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.08) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(239, 68, 68, 0.05) 0px, transparent 50%);
            background-attachment: fixed;
            min-height: 100vh;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 35px;
            padding-bottom: 25px;
            border-bottom: 1px solid var(--border);
        }

        h1 {
            margin: 0;
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.5px;
        }

        .controls {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        input[type="date"] {
            background: rgba(15, 23, 42, 0.6);
            color: var(--text-primary);
            border: 1px solid var(--border);
            padding: 10px 14px;
            border-radius: 8px;
            font-family: 'Outfit', sans-serif;
            font-size: 0.95rem;
            outline: none;
            transition: all 0.3s ease;
            color-scheme: dark;
            backdrop-filter: blur(4px);
        }

        input[type="date"]:focus {
            border-color: var(--accent-blue);
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
        }

        button.btn-delete {
            background: rgba(239, 68, 68, 0.15);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.3);
            padding: 10px 20px;
            border-radius: 8px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.95rem;
        }

        button.btn-delete:hover {
            background: var(--accent-red);
            color: #ffffff;
            border-color: var(--accent-red);
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
            transform: translateY(-1px);
        }

        button.btn-delete:active {
            transform: translateY(0);
        }

        .table-container {
            background: var(--surface-gb);
            border: 1px solid var(--border);
            border-radius: 12px;
            overflow: hidden;
            box-shadow: var(--shadow);
            backdrop-filter: blur(16px);
        }

        table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }

        th {
            background: rgba(10, 14, 23, 0.7);
            padding: 18px 24px;
            font-weight: 600;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-secondary);
            border-bottom: 1px solid var(--border);
        }

        td {
            padding: 22px 24px;
            border-bottom: 1px solid var(--border);
            vertical-align: top;
            transition: background-color 0.2s ease;
        }

        tr:last-child td {
            border-bottom: none;
        }

        tr {
            cursor: pointer;
            transition: opacity 0.3s ease, background-color 0.3s ease;
        }

        tr:hover {
            background-color: var(--surface-hover);
        }

        tr.read {
            opacity: 0.55;
        }
        
        tr.read:hover {
            opacity: 0.8;
        }

        .source-badge {
            display: inline-flex;
            align-items: center;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: 0.3px;
        }

        .source-badge.gmail {
            background: rgba(239, 68, 68, 0.1);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.2);
            box-shadow: 0 0 10px rgba(239, 68, 68, 0.05);
        }

        .source-badge.outlook {
            background: rgba(59, 130, 246, 0.1);
            color: #60a5fa;
            border: 1px solid rgba(59, 130, 246, 0.2);
            box-shadow: 0 0 10px rgba(59, 130, 246, 0.05);
        }

        .sender-name {
            font-weight: 600;
            color: #e2e8f0;
            margin-bottom: 4px;
            font-size: 0.95rem;
            word-break: break-all;
        }

        .sender-email {
            font-size: 0.8rem;
            color: var(--text-secondary);
            word-break: break-all;
        }

        .email-section {
            margin-bottom: 16px;
        }

        .email-section:last-child {
            margin-bottom: 0;
        }

        .section-title {
            font-size: 0.95rem;
            font-weight: 600;
            color: #f8fafc;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .section-title::before {
            content: "";
            display: inline-block;
            width: 4px;
            height: 12px;
            background-color: var(--accent-blue);
            border-radius: 2px;
        }

        .insight-list {
            margin: 0;
            padding-left: 18px;
            list-style-type: none;
        }

        .insight-list li {
            position: relative;
            margin-bottom: 8px;
            line-height: 1.6;
            font-size: 0.92rem;
            color: #cbd5e1;
        }

        .insight-list li:last-child {
            margin-bottom: 0;
        }

        .insight-list li::before {
            content: "•";
            color: var(--text-secondary);
            font-weight: bold;
            display: inline-block;
            width: 1em;
            margin-left: -1em;
            position: absolute;
            left: 0;
        }

        .insight-list li strong {
            color: #f1f5f9;
            font-weight: 500;
        }

        .highlight-value {
            color: #f59e0b;
            font-family: 'Outfit', sans-serif;
            font-weight: 600;
        }

        #notification {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: rgba(16, 185, 129, 0.95);
            color: white;
            padding: 14px 28px;
            border-radius: 10px;
            box-shadow: 0 10px 25px -5px rgba(16, 185, 129, 0.4);
            backdrop-filter: blur(8px);
            font-weight: 500;
            opacity: 0;
            transform: translateY(10px);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            z-index: 1000;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        #notification.show {
            opacity: 1;
            transform: translateY(0);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>今日情报列表 (InfoWorker)</h1>
            <div class="controls">
                <input type="date" id="datePicker">
                <button class="btn-delete" onclick="deleteEmails()">🗑️ 删除选中日期邮件</button>
            </div>
        </div>

        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        <th style="width: 140px;">信源 (Source)</th>
                        <th style="width: 260px;">发件人 (Sender)</th>
                        <th>重点消息 (Key Messages)</th>
                    </tr>
                </thead>
                <tbody>
"""

    for email in emails:
        email_id = email.get('id', '')
        source = email.get('source', 'Gmail')
        sender_raw = email.get('sender', '')
        subject = email.get('subject', '')
        content = email.get('content', '')
        
        # Parse sender details
        sender_name = sender_raw
        sender_email = ""
        if "<" in sender_raw and ">" in sender_raw:
            parts = sender_raw.split("<")
            sender_name = parts[0].strip().strip('"')
            sender_email = parts[1].replace(">", "").strip()
            
        # Get source class for styling
        source_class = source.lower()
        
        # Apply structured overrides if available
        if email_id in OVERRIDE_SUMMARIES:
            override = OVERRIDE_SUMMARIES[email_id]
            summary_header = f'<div style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 12px; letter-spacing: -0.2px;">{override["title"]}</div>'
            sections_html = ""
            for sec in override["sections"]:
                bullets_html = ""
                for b in sec["bullets"]:
                    bullets_html += f"                                    <li>{b}</li>\n"
                
                sections_html += f"""
                            <div class="email-section">
                                <div class="section-title">{sec['title']}</div>
                                <ul class="insight-list">
{bullets_html}                                </ul>
                            </div>"""
        else:
            clean_subj = subject.replace("[AINews]", "").strip()
            summary_header = f'<div style="font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 12px; letter-spacing: -0.2px;">{clean_subj}</div>' if clean_subj else ""
            
            # Dynamic fallback
            sections = parse_email_to_sections(content, subject)
            sections_html = ""
            for sec in sections:
                bullets_html = ""
                for b in sec["bullets"]:
                    bullets_html += f"                                    <li>{b}</li>\n"
                
                sections_html += f"""
                            <div class="email-section">
                                <div class="section-title">{sec['title']}</div>
                                <ul class="insight-list">
{bullets_html}                                </ul>
                            </div>"""

        html_content += f"""
                    <!-- Row {email_id} -->
                    <tr id="row-{email_id}" onclick="track('{email_id}', '{source}', '{subject.replace("'", "\\'")}')">
                        <td>
                            <span class="source-badge {source_class}">{source}</span>
                        </td>
                        <td>
                            <div class="sender-name">{sender_name}</div>
                            <div class="sender-email">{sender_email}</div>
                        </td>
                        <td>
                            {summary_header}
                            {sections_html}
                        </td>
                    </tr>
"""

    html_content += """
                </tbody>
            </table>
        </div>
    </div>

    <div id="notification">操作成功</div>

    <script>
        // Set default date to today
        document.getElementById('datePicker').valueAsDate = new Date();

        // Restore clicked state from localStorage on load
        document.addEventListener('DOMContentLoaded', () => {
            const clickedIds = JSON.parse(localStorage.getItem('clicked_emails') || '[]');
            clickedIds.forEach(id => {
                const row = document.getElementById(`row-${id}`);
                if (row) {
                    row.classList.add('read');
                }
            });
        });

        function showNotification(msg, isSuccess = true) {
            const notif = document.getElementById('notification');
            notif.textContent = msg;
            notif.style.background = isSuccess ? 'rgba(16, 185, 129, 0.95)' : 'rgba(239, 68, 68, 0.95)';
            notif.style.boxShadow = isSuccess ? '0 10px 25px -5px rgba(16, 185, 129, 0.4)' : '0 10px 25px -5px rgba(239, 68, 68, 0.4)';
            notif.classList.add('show');
            setTimeout(() => notif.classList.remove('show'), 3000);
        }

        async function track(id, source, title) {
            const row = document.getElementById(`row-${id}`);
            if (row) {
                row.classList.add('read');
                const clickedIds = JSON.parse(localStorage.getItem('clicked_emails') || '[]');
                if (!clickedIds.includes(id)) {
                    clickedIds.push(id);
                    localStorage.setItem('clicked_emails', JSON.stringify(clickedIds));
                }
            }

            try {
                const response = await fetch('http://localhost:8000/api/track', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ id, source, title, url: '' })
                });
                if (response.ok) {
                    console.log(`Tracked click for ${id}`);
                }
            } catch(e) { 
                console.error('Error tracking click:', e); 
            }
        }

        async function deleteEmails() {
            const dateStr = document.getElementById('datePicker').value;
            if(!dateStr) return;
            const formattedDate = dateStr.replace(/-/g, '/');
            
            if (!confirm(`确定要删除 ${formattedDate} 的所有订阅邮件吗？该操作不可逆。`)) {
                return;
            }

            try {
                const response = await fetch('http://localhost:8000/api/delete-emails', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ date: formattedDate })
                });
                if(response.ok) {
                    const res = await response.json();
                    const totalDeleted = (res.deleted_gmail || 0) + (res.deleted_outlook || 0);
                    showNotification(`✅ 已成功删除 ${totalDeleted} 封邮件`, true);
                    setTimeout(() => window.location.reload(), 1500);
                } else {
                    showNotification('❌ 删除失败：服务器返回错误', false);
                }
            } catch(e) {
                console.error(e);
                showNotification('❌ 删除失败', false);
            }
        }
    </script>
</body>
</html>
"""

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Generated {out_file} successfully.")

if __name__ == "__main__":
    generate()
