# -*- coding: utf-8 -*-
"""生成《蓝牙按键总表》Word 文档 → 桌面
依据：Core/Src/uart_cmd.c（2026-12-05 版本）
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()
normal = doc.styles['Normal']
normal.font.name = 'Microsoft YaHei'
normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

def set_zh(run, name='Microsoft YaHei', size=None, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    if size is not None: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if color is not None: run.font.color.rgb = RGBColor(*color)

def h1(t):
    p = doc.add_heading(level=1); set_zh(p.add_run(t), size=15, bold=True, color=(0xB3,0x26,0x1E)); return p

def h2(t):
    p = doc.add_heading(level=2); set_zh(p.add_run(t), size=12.5, bold=True, color=(0x1F,0x4E,0x79)); return p

def para(t, bold=False, color=None, size=10.5):
    p = doc.add_paragraph(); set_zh(p.add_run(t), size=size, bold=bold, color=color); return p

def bullet(t, prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if prefix:
        set_zh(p.add_run(prefix), size=10.5, bold=True, color=(0xB3,0x26,0x1E))
    set_zh(p.add_run(t), size=10.5); return p

def code(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(t); r.font.name = 'Consolas'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
    r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x8B,0x1A,0x12); return p

def warn(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.15)
    set_zh(p.add_run('⚠ 注意：'), size=10.5, bold=True, color=(0xC0,0x39,0x2B))
    set_zh(p.add_run(t), size=10.5); return p

def tip(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.15)
    set_zh(p.add_run('记住：'), size=10.5, bold=True, color=(0x2E,0x7D,0x32))
    set_zh(p.add_run(t), size=10.5); return p

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def cell_text(cell, t, bold=False, color=None, size=10.5, center=False):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
    if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_zh(p.add_run(t), size=size, bold=bold, color=color)

# 表格：首列按键（大号等宽），支持分组行
def key_table(rows, widths=(1.0, 1.9, 3.9)):
    table = doc.add_table(rows=0, cols=3)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    # 表头
    hr = table.add_row().cells
    for i, t in enumerate(['按键', '功能', '动作方式 / 回显']):
        cell_text(hr[i], t, bold=True, color=(0xFF,0xFF,0xFF), center=(i == 0))
        shade(hr[i], '1F4E79')
    for row in rows:
        if isinstance(row, tuple) and row[0] == '__GROUP__':
            r = table.add_row()
            m = r.cells[0].merge(r.cells[2])
            cell_text(m, row[1], bold=True, color=(0x1F,0x4E,0x79))
            shade(m, 'DCE6F1')
            continue
        k, fn, desc = row
        r = table.add_row().cells
        cell_text(r[0], k, bold=True, color=(0x8B,0x1A,0x12), center=True)
        cell_text(r[1], fn)
        cell_text(r[2], desc, size=10)
    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    return table

def simple_table(header, rows, widths):
    table = doc.add_table(rows=1, cols=len(header))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, t in enumerate(header):
        cell_text(table.rows[0].cells[i], t, bold=True, color=(0xFF,0xFF,0xFF))
        shade(table.rows[0].cells[i], '1F4E79')
    for row in rows:
        cells = table.add_row().cells
        for i, t in enumerate(row):
            cell_text(cells[i], t, size=10)
    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    return table

# ================= 标题 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('蓝牙按键总表'), size=22, bold=True, color=(0xB3,0x26,0x1E))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('RMstem 麦轮小车 · 走位 / 机械臂双模式 · USART1 9600 8N1'), size=11, color=(0x55,0x55,0x55))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('依据当前固件 Core/Src/uart_cmd.c 整理（2026-12-05）'), size=9.5, color=(0x88,0x88,0x88))

# ================= 一、概览 =================
h1('一、通信与总体规则')
simple_table(['项目', '说明'], [
    ['链路', '手机蓝牙 App → 蓝牙转串口模块 → STM32 USART1（PA9=TX / PA10=RX）'],
    ['串口参数', '9600 bps，8 数据位，无校验，1 停止位（8N1）'],
    ['协议', '单字符协议：每收到 1 个字符立刻执行，不需要回车；大小写均可'],
    ['回显', '板子会把收到的每个字符原样回显，App 上能看到发出去的是什么'],
    ['上电默认', '走位模式，速度 60%；灯快闪 4 下 = 新固件启动完成'],
    ['指示灯', 'PC13：亮 = 车轮在动 / 灯灭 = 停止'],
    ['两种模式', '手机按钮只有 11 格，走位和机械臂共用同一批按键；按 # 或 * 切换'],
], (1.2, 5.6))

warn('切换模式（# 或 *）会强制停车、退出循迹、清掉机械臂"按住"状态，并回一行当前关节角度。')
para('')

# ================= 二、走位模式 =================
h1('二、走位模式（默认）')

h2('2.1 运动控制（点按锁存，按 S 才停）')
key_table([
    ('F', '前进', '点一下开始，一直保持；按 S 停'),
    ('B', '后退', '同上'),
    ('L', '左平移', '麦轮横移，车身朝向不变'),
    ('R', '右平移', '同上'),
    ('Q', '原地左转', '定速 70%（45% 带不动原地转）'),
    ('E', '原地右转', '同上'),
    ('S', '停止', '同时退出自动循迹，回 S:STOP (TRACK-OFF)'),
])

h2('2.2 速度档')
key_table([
    ('1 ~ 9', '速度 10% ~ 90%', '立即生效；固件上限 80%，所以 8、9 都是 80%；开机默认 60%'),
])

h2('2.3 循迹（4 路 TCRT5000，PA4/PA5/PA8/PA11）')
key_table([
    ('A', '自动循迹 开 / 关', '开：回 A:TRACK-ON，10ms 修正一次，弯道自动降速；关：回 A:TRACK-OFF'),
    ('K', '循迹监视 开 / 关', '回 K:ON / K:OFF；开启后立即回一行，之后每 200ms 一行'),
], (1.0, 1.9, 3.9))
para('监视输出格式（左→右 4 路探头）：')
code('T:1010 e=-3 w=-24     e>0 线偏右，e<0 线偏左；w 为转向量')
tip('丢线超过 800ms 会自动停车并退出循迹，回 L:LOST-STOP，不会原地转圈。')

h2('2.4 机械臂手动微调（走位模式下也能调）')
para('每组按键点一下走一步：粗调 10°、精调 1°（按 D 切换）；每按一下自动回一行关节角度。')
key_table([
    ('I', '肩 +', 'PA0 肩（MG90S）'),
    ('J', '肩 −', ''),
    ('M', '肘 +', 'PA1 肘（SG90）'),
    ('N', '肘 −', ''),
    ('O', '夹爪 开', 'PA2 夹爪（SG90）'),
    ('P', '夹爪 合', ''),
    ('G', '底座 +', 'PA3 底座（MG90S），与机械臂模式 A 同方向'),
    ('H', '底座 −', ''),
    ('D', '精调开关', '10° ↔ 1°，回 D:FINE 1deg / D:COARSE 10deg'),
    ('T', '查询角度', '回 J:S90 E90 C90 B90（肩/肘/爪/底座）'),
    ('Z', '全部回中', '四关节回 90°，回 Z:CENTER'),
])

h2('2.5 舵机单路扫掠测试')
key_table([
    ('V', '肩 扫掠', '20° ~ 160° 往返一次后回 90°（约 1.5 秒）'),
    ('W', '肘 扫掠', ''),
    ('X', '夹爪 扫掠', ''),
    ('Y', '底座 扫掠', ''),
])

h2('2.6 一键动作（阻塞，执行期间收不到蓝牙指令）')
key_table([
    ('U', '取块：资源岛 → 车上料架', '约 3.8 秒：伸向岛 → 夹紧 → 抬起 → 转料架 → 降 → 松 → 抬'),
    ('C', '放块：车上料架 → 兑换槽', '约 3.9 秒：转料架 → 夹起 → 抬 → 转槽 → 降 → 松 → 抬'),
], (1.0, 2.4, 3.4))
warn('U / C 执行前会自动停车并退出循迹，防止车带着伸出的机械臂继续跑；动作中途不能打断。')

h2('2.7 电机自检')
key_table([
    ('0', 'M1 → M2 → M3 → M4 逐一转动', '每个 80% 速度转 1 秒，回显 M1/M2/M3/M4，整段约 6 秒'),
])

# ================= 三、机械臂模式 =================
h1('三、机械臂模式（按 # 或 * 进入）')
para('同样的 11 个按键重新映射到四个关节；按住连续动，松开或按 S 立即停。')

key_table([
    ('F', '肩 上', '按住连续动：粗调约 25°/s，精调约 12.5°/s'),
    ('B', '肩 下', '同上'),
    ('L', '肘 伸', ''),
    ('R', '肘 收', ''),
    ('Q', '夹爪 开', ''),
    ('E', '夹爪 合', ''),
    ('S', '松开：四关节全停', '只在有关节在动时回一行角度'),
    ('A', '底座 左（点按）', '每按一下 20°；精调时 2°'),
    ('K', '底座 右（点按）', '每按一下 20°；精调时 2°'),
    ('U', '查询角度', '回 J:S90 E90 C90 B90'),
    ('Z', '全部回中', '四关节回 90°，回 Z:CENTER'),
    ('D', '精调开关', '10°↔1°（同时影响按住速度 25↔12.5°/s、底座 20°↔2°）'),
    ('# / *', '切回走位模式', '强制停车 + 回一行关节角度'),
])
warn('机械臂模式下 G/H/I/J/M/N/O/P/T/V/W/X/Y/C/0/1~9 均无效（它们只在走位模式生效）。')

# ================= 四、关节限位 =================
h1('四、四个关节与软件限位')
simple_table(['关节', '引脚 / 型号', '软件限位', '回中值'], [
    ['1 肩', 'PA0 / MG90S', '30° ~ 140°', '90°'],
    ['2 肘', 'PA1 / SG90', '40° ~ 120°', '90°'],
    ['3 夹爪', 'PA2 / SG90', '20° ~ 90°（张开 ~80°、夹紧 ~32°）', '90°'],
    ['4 底座', 'PA3 / MG90S', '40° ~ 140°', '90°'],
], (1.0, 1.7, 2.9, 1.1))
tip('限位还没按实车标定，先保守取值。量出真实行程后改 ANG_MIN / ANG_MAX，宁可够不着也别顶死烧舵机。')

# ================= 五、常用操作顺序 =================
h1('五、常用操作顺序')
key_table([
    ('遥控走位', 'F/B/L/R/Q/E 调整位置', '到位后按 S 停稳（锁存模式，不按 S 不会停）'),
    ('取块', 'S → U', '先停稳再按 U，等动作跑完（约 4 秒）'),
    ('放块', 'S → C', '同上'),
    ('自动循迹', '放到线上 → A', '跑完或想接管前先按 S（S 会同时退出循迹）'),
    ('标定角度', 'D 切精调 → I/J/M/N/O/P/G/H 微调 → T 看数', '标好后用 U 前先 Z 回中'),
    ('确认固件', '上电看灯', '快闪 4 下 = 新固件在跑'),
], (1.2, 2.7, 2.9))

# ================= 六、安全与排查 =================
h1('六、安全与排查')
simple_table(['现象 / 场景', '处理'], [
    ['车乱跑、失控', '先发 S；仍不停就断电'],
    ['蓝牙掉线', '30 秒收不到任何指令自动停车（自动循迹模式下此保护不生效，注意）'],
    ['循迹开着想接管', '按 S：停车并同时退出循迹，不会被 10ms 循迹循环重新驱动'],
    ['一键动作不响应', 'U/C 是阻塞宏，跑完约 4 秒才恢复收指令，属正常'],
    ['App 上无回显', '查波特率 9600、蓝牙是否配对、TX/RX 是否交叉'],
    ['角度到不了目标', '先查是否顶到软件限位（第四节），再看舵机供电'],
    ['文档与程序不符', '以 Core/Src/uart_cmd.c 为准；uart_cmd.h 顶部注释仍是旧版（500ms / 55%），已过期'],
], (1.9, 4.9))

# ================= 结尾 =================
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('—— 锁存式操作：点一下就走，按 S 才停 ——'), size=10.5, color=(0x88,0x88,0x88))

out = r'C:\Users\Stephen coast\Desktop\蓝牙按键总表.docx'
doc.save(out)
print('已生成:', out)
