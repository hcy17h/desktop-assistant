from PIL import Image, ImageDraw, ImageFont

# 创建画布 (宽度, 高度)
img = Image.new('RGB', (800, 600), color='white')
draw = ImageDraw.Draw(img)

# 尝试加载中文字体，若无则使用默认字体
try:
    font_title = ImageFont.truetype("msyh.ttc", 20)  # 微软雅黑
    font_normal = ImageFont.truetype("msyh.ttc", 16)
    font_small = ImageFont.truetype("msyh.ttc", 14)
except:
    font_title = ImageFont.load_default()
    font_normal = ImageFont.load_default()
    font_small = ImageFont.load_default()

# 定义颜色
color_presentation = (225, 245, 254)  # 浅蓝
color_business = (255, 249, 196)      # 浅黄
color_infra = (232, 245, 233)         # 浅绿
border_color = (0, 0, 0)
text_color = (0, 0, 0)

# 绘制分层矩形
layers = [
    ("表示层 (Presentation Layer)", 50, 40, 700, 120, color_presentation),
    ("业务逻辑层 (Business Logic Layer)", 50, 190, 700, 140, color_business),
    ("基础设施层 (Infrastructure Layer)", 50, 360, 700, 180, color_infra),
]

for title, x, y, w, h, color in layers:
    draw.rectangle([x, y, x+w, y+h], fill=color, outline=border_color, width=2)
    draw.text((x+10, y+5), title, fill=text_color, font=font_title)

# 表示层内部组件
draw.rectangle([120, 75, 250, 110], outline=border_color, fill=(255,255,255))
draw.text((130, 80), "app.py (PyQt5)", fill=text_color, font=font_normal)
draw.rectangle([550, 75, 680, 110], outline=border_color, fill=(255,255,255))
draw.text((560, 80), "main.py (Tkinter)", fill=text_color, font=font_normal)
draw.text((320, 125), "聊天气泡 / 输入框 / 托盘图标", fill=text_color, font=font_small)

# 业务逻辑层内部组件
draw.rectangle([120, 230, 280, 275], outline=border_color, fill=(255,255,255))
draw.text((130, 240), "intent_parser.py", fill=text_color, font=font_normal)
draw.rectangle([520, 230, 680, 275], outline=border_color, fill=(255,255,255))
draw.text((530, 240), "action_executor.py", fill=text_color, font=font_normal)
draw.text((320, 295), "意图解析 (LLM)  →  动作执行", fill=text_color, font=font_small)

# 基础设施层内部组件
components = [
    ("本地大模型服务", 80, 400),
    ("操作系统 API", 230, 400),
    ("文件系统/回收站", 400, 400),
    ("网络浏览器", 570, 400),
]
for text, x, y in components:
    draw.rectangle([x, y, x+150, y+35], outline=border_color, fill=(255,255,255))
    draw.text((x+5, y+8), text, fill=text_color, font=font_small)

# 绘制箭头（使用简单线条 + 三角形）
def draw_arrow(start, end):
    draw.line([start, end], fill=border_color, width=2)
    # 画箭头三角形（简化为一个小三角）
    if end[0] > start[0]:  # 向右
        triangle = [(end[0]-10, end[1]-5), end, (end[0]-10, end[1]+5)]
    elif end[0] < start[0]:  # 向左
        triangle = [(end[0]+10, end[1]-5), end, (end[0]+10, end[1]+5)]
    elif end[1] > start[1]:  # 向下
        triangle = [(end[0]-5, end[1]-10), end, (end[0]+5, end[1]-10)]
    else:  # 向上
        triangle = [(end[0]-5, end[1]+10), end, (end[0]+5, end[1]+10)]
    draw.polygon(triangle, fill=border_color)

# 从表示层到业务逻辑层的箭头
draw_arrow((185, 160), (185, 190))
draw_arrow((615, 160), (615, 190))

# 从业务逻辑层到基础设施层的箭头
draw_arrow((185, 330), (185, 360))
draw_arrow((615, 330), (615, 360))

# 底部说明文字
draw.text((50, 570), "数据流：用户输入 → GUI → 意图解析 → 动作执行 → 系统操作 → 返回结果", fill=(100,100,100), font=font_small)

img.save("three_layer_architecture.png")
print("架构图已保存为 three_layer_architecture.png")