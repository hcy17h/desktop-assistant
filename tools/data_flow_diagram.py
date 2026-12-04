import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(14, 12))
ax.set_xlim(0, 14)
ax.set_ylim(0, 12)
ax.axis('off')

# 定义节点 (x_center, y_center, 文本, 颜色)
nodes = [
    (7, 10.6, "用户自然语言指令", '#E0E0E0'),
    (7, 9.0, "表示层 (GUI)\napp.py / main.py\n\n• 获取输入文本\n• 显示用户气泡\n• 更新对话历史\n• 启动后台线程", '#E1F5FE'),
    (4, 6.2, "意图解析模块\nintent_parser.py\n\n• 构造 messages\n• 调用本地大模型\n• 解析 JSON 输出", '#FFF9C4'),
    (10, 6.2, "本地大模型服务\nlocalhost:1234/v1\n(qwen2.5-7b)", '#E8F5E9'),
    (7, 3.6, "动作执行模块\naction_executor.py\n\n根据 action 分发:\n• open_app\n• search_file\n• open_url\n• system_control\n• file_operation\n• chat/unknown", '#FFF9C4'),
    (7, 1.2, "基础设施层\n操作系统 API / 文件系统 / 回收站 / 网络浏览器", '#E8F5E9'),
    (7, 0.0, "执行结果返回 GUI → 用户看到回复", '#E0E0E0'),
]

# 绘制节点（带自适应宽度的圆角矩形）
for x, y, text, color in nodes:
    lines = text.split('\n')
    line_height = 0.35
    height = len(lines) * line_height + 0.5
    # 宽度根据最长行估算
    max_len = max(len(line) for line in lines)
    width = min(5.5, max(3.5, max_len * 0.12))  # 宽度限制 3.5~5.5
    rect = mpatches.FancyBboxPatch((x - width/2, y - height/2), width, height,
                                   boxstyle="round,pad=0.1",
                                   facecolor=color, edgecolor='black', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x, y, text, ha='center', va='center', fontsize=9)

# 节点坐标用于画箭头 (手动微调)
pos = {
    "user": (7, 10.6),
    "gui": (7, 9.0),
    "parser": (4, 6.2),
    "llm": (10, 6.2),
    "executor": (7, 3.6),
    "infra": (7, 1.2),
    "result": (7, 0.0),
}

def arrow(start, end, label, offset_side=''):
    x1, y1 = start
    x2, y2 = end
    # 计算箭头起点/终点偏移（避开节点矩形）
    if abs(x1 - x2) < 0.5:  # 垂直箭头
        if y2 > y1:
            start_adj = (x1, y1 + 0.3)
            end_adj = (x2, y2 - 0.3)
        else:
            start_adj = (x1, y1 - 0.3)
            end_adj = (x2, y2 + 0.3)
    elif abs(y1 - y2) < 0.5:  # 水平箭头
        if x2 > x1:
            start_adj = (x1 + 0.5, y1)
            end_adj = (x2 - 0.5, y2)
        else:
            start_adj = (x1 - 0.5, y1)
            end_adj = (x2 + 0.5, y2)
    else:  # 斜向
        start_adj = (x1, y1)
        end_adj = (x2, y2)

    ax.annotate("", xy=end_adj, xytext=start_adj,
                arrowprops=dict(arrowstyle="->", lw=1.5, color='gray'))

    if label:
        # 标签位置按偏移防止重叠
        if offset_side == 'top':
            mx, my = (x1 + x2)/2, (y1 + y2)/2 + 0.2
        elif offset_side == 'bottom':
            mx, my = (x1 + x2)/2, (y1 + y2)/2 - 0.2
        elif offset_side == 'left':
            mx, my = (x1 + x2)/2 - 0.3, (y1 + y2)/2
        else:
            mx, my = (x1 + x2)/2, (y1 + y2)/2
        ax.text(mx, my, label, ha='center', fontsize=8, color='blue',
                bbox=dict(facecolor='white', edgecolor='none', alpha=0.7))

# 绘制箭头（起点 -> 终点, 标签, 偏移方向）
arrow(pos["user"], pos["gui"], "")
arrow(pos["gui"], pos["parser"], "用户输入 + 对话历史", offset_side='left')
arrow(pos["parser"], pos["llm"], "HTTP 请求 (JSON)", offset_side='top')
arrow(pos["llm"], pos["parser"], "LLM 响应 (JSON)", offset_side='bottom')
arrow(pos["parser"], pos["executor"], "结构化意图 dict", offset_side='left')
arrow(pos["executor"], pos["infra"], "调用系统 API", offset_side='left')
arrow(pos["infra"], pos["executor"], "执行结果", offset_side='right')
arrow(pos["executor"], pos["gui"], "结果字符串", offset_side='right')
arrow(pos["gui"], pos["result"], "格式化显示", offset_side='left')

# 添加标题
ax.text(7, 11.2, "桌面问答助手 - 核心数据流图", ha='center', fontsize=18, fontweight='bold')
ax.text(7, 0.4, "数据流方向：用户 → GUI → 意图解析 ↔ LLM → 动作执行 → 基础设施 → 返回结果",
        ha='center', fontsize=9, color='gray')

plt.tight_layout()
plt.savefig("data_flow_diagram.png", dpi=150, bbox_inches='tight')
print("优化后的数据流图已保存为 data_flow_diagram.png")
plt.show()