# -*- coding: utf-8 -*-
"""生成《机械臂调试手册》Word 文档 → 桌面"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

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

def h3(t):
    p = doc.add_heading(level=3); set_zh(p.add_run(t), size=11, bold=True, color=(0x33,0x33,0x33)); return p

def para(t, bold=False, color=None, size=10.5):
    p = doc.add_paragraph(); set_zh(p.add_run(t), size=size, bold=bold, color=color); return p

def bullet(t, prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if prefix:
        set_zh(p.add_run(prefix), size=10.5, bold=True, color=(0xB3,0x26,0x1E))
    set_zh(p.add_run(t), size=10.5); return p

def num(t, prefix):
    p = doc.add_paragraph(style='List Number')
    set_zh(p.add_run(t), size=10.5); return p

def code(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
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

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Light Grid Accent 1'
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        set_zh(c.paragraphs[0].add_run(htxt), size=10, bold=True, color=(0xFF,0xFF,0xFF))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            set_zh(cells[i].paragraphs[0].add_run(str(v)), size=9.5)
    doc.add_paragraph(); return t

# ================= 封面 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n\n\n机械臂调试手册'), size=28, bold=True, color=(0x1A,0x1A,0x1A))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('四自由度舵机机械臂 · 示教与调试全流程'), size=14, color=(0xB3,0x26,0x1E))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n从摆车到示教、从验证到比赛操作\nRMstem 循迹小车'), size=11.5, color=(0x55,0x55,0x55))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n2026-12-02'), size=10, color=(0x88,0x88,0x88))
doc.add_page_break()

# ================= 一、五个前提 =================
h1('一、调试前必须懂的 5 件事')

h2('1. 舵机是"开环"的——只能示教，不能算')
para('舵机内部没有位置反馈，单片机不知道它实际转到了哪。所以你无法"计算"出该给多少度，只能手动挪到位、读出角度、存成常量。')

h2('2. 整套动作只记角度，不测位置——车必须停对')
para('按 U/C 时，机械臂只是"把示教时的角度重放一遍"。如果车停的位置偏了、车头歪了，重放出来的动作就会对不上。')
warn('示教和比赛，车必须停在同一个位置、同一个朝向。建议在地上贴胶带做标记。')

h2('3. 一切动作从 Z（回中）开始')
para('Z 把四个关节都设回 90°，给机械臂一个固定、安全的起点。这样无论之前是什么姿势，按 U 走的路径都是同一条，不会扫到车体或桌面。')

h2('4. 先定限位，再示教')
para('ANG_MIN/ANG_MAX 是每个关节的机械安全范围。没定好就手动调，舵机可能顶到结构上堵转——嗡嗡响、发烫、电流大，久了烧舵机。')

h2('5. 一次只改一个宏，改完烧录再验证')
para('同时改两个角度，动作不对时你分不清是谁造成的。慢就是快。')

# ================= 二、关节与按键 =================
doc.add_page_break()
h1('二、四个关节与按键总表')

h2('2.1 关节分工')
table(['关节', '通道/引脚', '舵机型号', '作用'],
      [['肩', 'TIM2_CH1 / PA0', 'MG90S（金属齿）', '抬起、放下整条手臂'],
       ['肘', 'TIM2_CH2 / PA1', 'SG90（塑料齿）', '手臂伸缩'],
       ['夹爪', 'TIM2_CH3 / PA2', 'SG90（塑料齿）', '夹紧、松开'],
       ['底座', 'TIM2_CH4 / PA3', 'MG90S（金属齿）', '整体水平转向']])

h2('2.2 调试按键（对话模式里一次发一个字母）')
table(['按键', '作用', '备注'],
      [['Z', '四关节回中 90°', '示教前、按 U 前必按'],
       ['T', '读四个关节当前角度', '回传格式 J:S90 E90 C90 B90'],
       ['D', '切换步长 10° / 1°', '先粗调后精调'],
       ['G / H', '底座 + / −', '转向资源岛、料架、槽'],
       ['I / J', '肩 + / −', '调高度'],
       ['M / N', '肘 + / −', '调伸出距离'],
       ['O / P', '夹爪 开 / 合', '示教夹紧用 P 一点点合'],
       ['V / W / X / Y', '肩/肘/爪/底座 扫描测试', '第一次上电验证用'],
       ['U', '整套取球动作', '示教完成后验证'],
       ['C', '整套放球动作', '示教完成后验证'],
       ['S', '停车（并退出循迹）', '任何意外先发它']])
warn('V/W/X/Y 扫描不会更新软件记录的角度。扫描完必须按 Z 回中，否则第一次按 U 机械臂会"跳"。')

# ================= 三、示教前准备 =================
h1('三、示教前的准备（安全第一）')
num('断电状态下装好机械臂，手动把四个关节摆到行程中间附近，再上电。', '')
num('上电，PC13 闪 4 下 = 固件正常。', '')
num('发 S：车必须完全不动。动了立刻断电查线。', '')
num('发 Z：四关节回中。观察有没有哪个关节顶住结构。', '')
num('逐个发 V/W/X/Y 扫描（肩/肘/爪/底座），记录三件事：', '')
bullet('方向：角度增大是抬起还是压下？反了记下来（见第八章）。', '① ')
bullet('行程：转到哪会顶住或撞结构？顶住前 5~10° 就是限位。', '② ')
bullet('异响：有嗡嗡声立刻断电，说明已堵转。', '③ ')
num('扫描完发 Z，让软件记录和实际位置重新一致。', '')

# ================= 四、怎么判断偏了 =================
doc.add_page_break()
h1('四、怎么判断"偏了"——肉眼对齐清单')
para('不用任何仪器，眼睛看。每一步对应一个检查点：')
table(['动作', '看什么（判断标准）', '不对时改哪个'],
      [['底座转向', '手臂伸出方向正对目标（球/孔）', 'A_BASE_PICK / RACK / SLOT'],
       ['肩降到取球高度', '夹爪中心与球中心同高', 'A_SH_PICK'],
       ['肘伸出', '夹爪够得着球，不差一截、不顶墙', 'A_EL_STRAIGHT'],
       ['夹爪张开', '张开的口子把球包在中间', 'A_CLAW_OPEN'],
       ['夹紧', '爪贴住球面，球不歪；抬起不滑', 'A_CLAW_CLOSE'],
       ['抬起', '球离台面 3~5cm，不蹭台', 'A_SH_UP'],
       ['转到料架/槽', '爪在孔口正上方', 'A_BASE_RACK / SLOT'],
       ['下降放球', '球垂直落进孔，不蹭边', 'A_SH_RACK / DROP']])

# ================= 五、完整流程 =================
h1('五、完整示教流程（照着做）')

h2('第 0 步：摆好场景')
code('车停在资源岛旁（比赛时的那个位置！）\n球放在资源岛台面上\n地上贴胶带，标记车头和停车位置')
warn('这一行决定了后面所有角度有没有意义。车挪 5cm，全部白示教。')

h2('第 1 步：回中并确认')
code('发 Z → 发 T → 应回 J:S90 E90 C90 B90')

h2('第 2 步：先定限位')
para('用 G/H、I/J、M/N 把每个关节手动挪到"机械极限前 5~10°"，按 T 读数，填进：')
code('static const uint8_t ANG_MIN[5] = {0, 肩, 肘, 爪, 底座};\nstatic const uint8_t ANG_MAX[5] = {0, 肩, 肘, 爪, 底座};\n/* 下标：1=肩 2=肘 3=爪 4=底座，0 号不用 */')

h2('第 3 步：示教取球位（四个角度一起）')
code('O   张爪\nI/J 肩降到与球同高\nM/N 肘伸到够着球\nG/H 底座正对球\nD   切成 1° 微调到"夹爪中心正好框住球"\nT   读数')
para('回传 J:S55 E90 C80 B120 对应填写：')
table(['回传', '含义', '填到宏'],
      [['S', '肩', 'A_SH_PICK'],
       ['E', '肘', 'A_EL_STRAIGHT'],
       ['C', '爪', 'A_CLAW_OPEN'],
       ['B', '底座', 'A_BASE_PICK']])

h2('第 4 步：示教夹紧')
para('按 P 一点点合，到"贴住球但不压坏"，再往紧的方向多 3~5°（过冲，靠堵转力矩保证不滑）。按 T 读 C 值 → A_CLAW_CLOSE。')

h2('第 5 步：示教抬起')
para('按 I 抬到球离台面 3~5cm。按 T 读 S 值 → A_SH_UP。')

h2('第 6 步：示教料架口')
para('把球放到车上料架里（模拟取完球的状态），转底座对准料架孔、降肩到孔口上方。读角度 → A_BASE_RACK、A_SH_RACK。')

h2('第 7 步：示教兑换槽口')
para('同理对准兑换槽 → A_BASE_SLOT、A_SH_DROP。')
para('如果料架和槽都在车头正前方：A_BASE_RACK = A_BASE_SLOT = A_BASE_PICK（三个填同一个值），"转底座"那步会自动变成空动作，省时间。')

h2('第 8 步：一次性填宏、烧录、验证')
code('把纸上记的 10 个角度全部填进 uart_cmd.c 第 116~125 行\n→ 编译烧录\n→ 发 Z（回中）\n→ 发 U（看取球全套）\n→ 发 C（看放球全套）')

# ================= 六、记录表 =================
doc.add_page_break()
h1('六、示教记录表（打印出来边测边填）')
table(['项目', '肩 S', '肘 E', '爪 C', '底座 B'],
      [['上电回中', '90', '90', '90', '90'],
       ['机械下限 ANG_MIN', '', '', '', ''],
       ['机械上限 ANG_MAX', '', '', '', ''],
       ['取球位（A_BASE_PICK / SH_PICK / EL_STRAIGHT / CLAW_OPEN）', '', '', '', ''],
       ['夹紧（A_CLAW_CLOSE）', '—', '—', '', '—'],
       ['抬起（A_SH_UP）', '', '—', '—', '—'],
       ['料架口（A_BASE_RACK / SH_RACK）', '', '', '—', ''],
       ['槽口（A_BASE_SLOT / SH_DROP）', '', '', '—', '']])

h1('七、按 U/C 验证与排错')
para('示教完按 U，按"看到的现象"定位改哪个宏：')
table(['看到的现象', '改哪个宏', '怎么改'],
      [['伸出去没对准球', 'A_BASE_PICK / A_SH_PICK', '按偏差方向加减 2~5°'],
       ['对准了但够不着', 'A_EL_STRAIGHT 或 A_SH_PICK', '肘多伸 / 肩再降'],
       ['夹了但抬起时球滑落', 'A_CLAW_CLOSE', '往更紧的方向加 3~5°'],
       ['转到料架，爪不在孔正上方', 'A_BASE_RACK', '转多/转少几度'],
       ['放球时球卡在爪里', 'A_SH_RACK', '再降一点 / 检查张开顺序'],
       ['球落不进孔', 'A_BASE_RACK / A_SH_DROP', '对准 + 高度'],
       ['整套动作中途撞到东西', '相关 A_*', '调小角度，或加中间过渡位']])
warn('每次只改一个宏、烧一次、验一次。')

# ================= 八、常见问题 =================
h1('八、五个常见问题')

h2('8.1 某个关节方向反了（角度增大反而往下压）')
para('两种办法。推荐代码法：在 servo.c 加一张方向表，示教时仍按"角度大=抬"的直觉填。')
code('static const uint8_t REV[5] = {0, 0, 0, 0, 0};   /* 测出哪路反了就改哪一位为 1 */\n\nvoid servo_set(uint8_t id, uint8_t angle)\n{\n    ...\n    if (REV[id]) angle = 180 - angle;\n    ...\n}')

h2('8.2 舵机嗡嗡响、发热、抖')
para('顶到机械极限（或脉冲超出行程）了，属于堵转，几十秒就能烧舵机。两件事同时做：')
para('① 立刻断电，松开按键，把该关节的 ANG_MIN/ANG_MAX 往回收 5~10°。')
para('② 确认 servo.c 的脉宽映射是标准 1000~2000us。0.5~2.5ms 是少数数字舵机的量程，SG90/MG90S 用它会顶内部限位，同样嗡嗡响发烫。')

h2('8.3 0~180° 但实际转不到底')
para('便宜舵机标称 180°，实际常只有 170° 左右；而且 1000~2000us 这个标准行程本来就有个体差异。示教时以"实际能到的位置"为准填角度，不要执着于 0/180。真需要微调，把 servo.c 换算公式的端点整体平移（如 1050~2050），不要往两端放宽。')

h2('8.4 用 V/W/X/Y 扫描后，第一次按 U 会"跳"')
para('扫描只动了舵机，没更新软件记录的角度。按 Z 回中再继续。')

h2('8.5 动作进行中撞到东西，按 S 没反应')
para('这是已知设计缺陷：动作函数是阻塞的，4 秒内主循环卡住、收不到新指令。只能断电。改进方向：拆成状态机。')

# ================= 九、宏清单 =================
doc.add_page_break()
h1('九、要改的宏在哪（uart_cmd.c）')
h2('9.1 十个姿势宏（第 116~125 行）')
table(['宏', '当前占位', '含义', '用在哪一步'],
      [['A_BASE_PICK', '120', '底座朝资源岛', 'U ①'],
       ['A_BASE_RACK', '60', '底座朝车上料架', 'U ④、C ①'],
       ['A_BASE_SLOT', '60', '底座朝兑换槽', 'C ④'],
       ['A_SH_PICK', '55', '肩：取球高度', 'U ①'],
       ['A_SH_UP', '110', '肩：抬起高度', 'U ③⑦、C ③⑦'],
       ['A_SH_RACK', '70', '肩：料架孔口高度', 'U ⑤、C ①'],
       ['A_SH_DROP', '70', '肩：槽口高度', 'C ⑤'],
       ['A_EL_STRAIGHT', '90', '肘：伸直', 'U/C ①'],
       ['A_CLAW_OPEN', '80', '爪：张开', '多处'],
       ['A_CLAW_CLOSE', '32', '爪：夹紧', 'U ②、C ②']])

h2('9.2 八个限位值（第 63~64 行）')
code('static const uint8_t ANG_MIN[5] = {0, 20, 30, 20, 30};\nstatic const uint8_t ANG_MAX[5] = {0, 160, 150, 90, 150};\n/* 下标：1=肩 2=肘 3=爪 4=底座 */')

# ================= 十、比赛操作 =================
h1('十、比赛时怎么操作')

h2('10.1 赛前检查（10 分钟）')
table(['检查项', '标准'],
      [['电池', '满电（舵机+电机同时动，半电易复位）'],
       ['蓝牙', '已配对、App 显示已连接、Tx/Rx 有数'],
       ['S', '车纹丝不动'],
       ['Z + T', '回 J:S90 E90 C90 B90'],
       ['空跑 U', '取球动作正常'],
       ['空跑 C', '放球动作正常'],
       ['停车位/车头朝向', '与示教时一致（胶带标记）']])

h2('10.2 比赛操作脚本')
code('开车到资源岛旁 → 停稳（顶墙/停线）\n→ 发 S（停车 + 退出循迹）\n→ 等 0.5 秒确认不动\n→ 发 U → 等 5 秒，什么都别按\n→ 看球是否上车\n→ 开车到兑换区 → 停稳 → 发 S\n→ 发 C → 等 5 秒\n→ 完成')

warn('动作期间（4~5 秒）不要按任何键：主循环卡住、串口只缓存 1 字节，乱按会被覆盖成意外指令。')

h2('10.3 必须赛前修的隐患')
para('循迹开着时按 U：动作结束后 g_track_auto 还是 1，车会带着伸出的机械臂继续循迹跑走。')
para('修法：在 pose_take() 和 pose_drop() 开头各加一行：')
code('g_track_auto = 0;   /* 动作期间退出循迹，防止动作结束车自己跑 */')

h2('10.4 紧急预案')
table(['状况', '处理'],
      [['动作中撞到东西', '断电（S 无效）'],
       ['动作结束球掉了', '退回重对位，再按 U'],
       ['车乱跑', '发 S；不行断电'],
       ['蓝牙断了', '30 秒自动停（循迹模式下此保护失效，注意）']])

h2('10.5 停车精度的保障（结构吸收误差）')
para('比赛不可能停得一模一样。用结构和动作把容忍范围做大：')
bullet('车头加导板顶住挡墙停 —— 位置可重复到 ±3~5mm。', '① ')
bullet('地面贴停车黑线 —— 循迹探头看到就停。', '② ')
bullet('夹爪开口做喇叭口 —— 横向偏 1cm 也能兜进球。', '③ ')
bullet('先高后降 —— 先到球正上方，再垂直下降，不斜着刮。', '④ ')
para('测一次你自己的容忍范围：把车分别偏 1cm / 2cm / 3cm 按 U，看还能不能抓起来——这个数字就是停车的精度要求。')

# ================= 结尾 =================
h1('十一、一页总结')
table(['环节', '要点'],
      [['本质', '舵机开环 → 只能示教，不能算'],
       ['起点', '任何动作前先 Z 回中'],
       ['顺序', '定限位 → 示教取球 → 夹紧 → 抬起 → 料架 → 槽 → 填宏 → 烧录 → 按 U 验'],
       ['判断', '眼睛看对齐：爪对球、爪对孔'],
       ['修改', '一次只改一个宏，重烧再验'],
       ['比赛', '停稳 → S → U → 等 5 秒；停稳 → S → C'],
       ['隐患', '循迹开着按 U，动作后车会跑（加 g_track_auto = 0）'],
       ['可靠', '顶墙停车 + 喇叭口夹爪 + 张停抬 + 10 次统计']])

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('—— 示教是手工活，多测一次少翻一次车 ——'), size=10.5, color=(0x88,0x88,0x88))

out = r'C:\Users\Stephen coast\Desktop\机械臂调试手册.docx'
doc.save(out)
print('已生成:', out)
