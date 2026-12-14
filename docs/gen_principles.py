# -*- coding: utf-8 -*-
"""生成 STM32 原理笔记（定时器·串口·中断）Word 文档 → 桌面"""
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
    p = doc.add_heading(level=1); r = p.add_run(t)
    set_zh(r, size=15, bold=True, color=(0xB3,0x26,0x1E)); return p

def h2(t):
    p = doc.add_heading(level=2); r = p.add_run(t)
    set_zh(r, size=12.5, bold=True, color=(0x1F,0x4E,0x79)); return p

def h3(t):
    p = doc.add_heading(level=3); r = p.add_run(t)
    set_zh(r, size=11, bold=True, color=(0x33,0x33,0x33)); return p

def para(t, bold=False, color=None, size=10.5):
    p = doc.add_paragraph(); r = p.add_run(t)
    set_zh(r, size=size, bold=bold, color=color); return p

def bullet(t, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r0 = p.add_run(bold_prefix); set_zh(r0, size=10.5, bold=True, color=(0xB3,0x26,0x1E))
    r = p.add_run(t); set_zh(r, size=10.5)
    return p

def code(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(t)
    r.font.name = 'Consolas'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
    r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x8B,0x1A,0x12)
    return p

def ans(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    r0 = p.add_run('面试答法：'); set_zh(r0, size=10.5, bold=True, color=(0x2E,0x7D,0x32))
    r = p.add_run(t); set_zh(r, size=10.5)
    return p

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Light Grid Accent 1'
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(htxt); set_zh(r, size=10, bold=True, color=(0xFF,0xFF,0xFF))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v)); set_zh(r, size=9.5)
    doc.add_paragraph(); return t

# ================= 封面 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n\n\nSTM32 原理笔记'); set_zh(r, size=28, bold=True, color=(0x1A,0x1A,0x1A))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('定时器 · 串口 · 中断'); set_zh(r, size=16, color=(0xB3,0x26,0x1E))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n对照《速腾》课程表 · 学到 10.4\n以 RMstem 循迹小车为例'); set_zh(r, size=11.5, color=(0x55,0x55,0x55))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('\n2026-12-01'); set_zh(r, size=10, color=(0x88,0x88,0x88))
doc.add_page_break()

# ================= 使用说明 =================
h1('〇、这份笔记怎么用')
para('对应《速腾》课程表第一档的三块内容，把"原理"从课里抽出来，落成能复述、能回答追问的形式。')
table(['课程', '状态', '对应本笔记'],
      [['13.x 通用定时器', '已学', '第一章'],
       ['7.x USART', '已学', '第二章'],
       ['10.1~10.4 中断与 NVIC', '已学（当前）', '第三章'],
       ['10.5~10.18 中断进阶', '待学', '第三章末尾"下一步"']])
para('每一章的结构固定：原理 → 关键数字 → 你车上怎么用 → 面试怎么答。建议先读一遍，第二遍只看加粗和"面试答法"。')

# ================= 第一章 定时器 =================
doc.add_page_break()
h1('一、定时器原理（13.x）')

h2('1.1 本质：一个数数的计数器')
para('定时器内部就是一个计数器 CNT，跟着时钟一下一下往上数。围绕它有三个"旋钮"：')
table(['旋钮', '全称', '作用', '类比'],
      [['时钟', '72MHz', '数数的节拍', '秒表走一格的速度'],
       ['PSC', '预分频器', '给节拍"减速"：每 N 个节拍才数一次', '减速齿轮'],
       ['ARR', '自动重装值', '数到这个值归零，一个周期结束', '跑到终点线']])
para('所以一个周期 = (PSC+1) × (ARR+1) 个时钟节拍。')

h2('1.2 频率公式（必须会算）')
code('频率 = 72MHz ÷ (PSC+1) ÷ (ARR+1)\n\n本车电机 PWM：\n  72,000,000 ÷ 72 ÷ 100 = 10,000 Hz = 10 kHz\n  即 PSC=71、ARR=99')
para('记忆方法：72MHz 先被 PSC 减速成 1MHz（每微秒数一下），再数 100 个数算一个周期 → 每周期 100 微秒 → 10kHz。')
ans('"72MHz 先 72 分频变成 1MHz，每微秒计一个数；ARR 数到 100 归零，一个周期 100 微秒，所以是 10kHz。"')

h2('1.3 档位与精度（ARR+1 是尺子刻度）')
para('计数器一个周期会走 0、1、2 …… 直到 ARR，共 ARR+1 个刻度。PWM 占空比的精度 = 1/(ARR+1)。')
table(['PSC+1', 'ARR+1', '乘积', '频率', '占空比精度'],
      [['72', '100', '7200', '10kHz', '1%（本车现状）'],
       ['8', '900', '7200', '10kHz', '0.11%'],
       ['7.2 ✗', '1000', '7200', '—', 'PSC 必须整数，做不到']])
para('关键关系：频率锁定 10kHz 时，(PSC+1)×(ARR+1) 恒等于 7200。想要更多刻度，就要从 PSC 那里"匀"倍数过来——改一个必须改另一个。')
ans('"想提高调速精度，就加大 ARR、同时减小 PSC，保持两者乘积不变，频率还是 10kHz。PSC 只能取整数，所以不是任意档位都能做到。"')

h2('1.4 输出比较 → PWM 是怎么"比较"出来的')
para('输出比较：计数器 CNT 每数一下，就和比较寄存器 CCR 比一次。CNT < CCR 时输出有效电平（PWM 模式 1），否则输出相反电平。')
code('PWM 模式 1 的波形（ARR=99，CCR=30）：\n  0~29  : 输出高（有效）\n  30~99 : 输出低\n  占空比 = CCR / (ARR+1) = 30%')

h2('1.5 预装载与影子寄存器（12.6，面试高频）')
para('问题：运行中直接改 CCR，如果改的时机正好卡在比较点附近，会输出一个畸形脉冲（毛刺）。')
para('解决：CCR/ARR 都有"影子寄存器"。你写进去的新值先放在预装载寄存器里，等到周期结束（更新事件）才整体搬进工作寄存器——所以波形永远是完整的。')
code('motor.c  : CCMR1 = (6u<<4) | (1u<<3)   ← bit3 是 OC1PE，预装载【开】\nservo.c  : CCMR1 = (6<<4)  | (6<<12)    ← 没设 PE，预装载【关】')
para('为什么舵机可以不开？舵机每 20ms 才更新一次角度，写入时机宽松，偶尔的瞬间错位肉眼不可见；电机 PWM 是 10kHz，每 100μs 一个周期，必须靠预装载保证波形干净。')
ans('"电机 PWM 开了预装载，改 CCR 要等更新事件才生效，保证输出没有毛刺；舵机周期长、对瞬间毛刺不敏感，所以没开。这是两者对寄存器配置的实际差异。"')

h2('1.6 对照 motor.c 的寄存器配置')
table(['寄存器', '本车取值', '含义'],
      [['CR1', 'ARPE | CEN', '自动重装使能 + 启动计数'],
       ['PSC', '71', '72 分频 → 1MHz'],
       ['ARR', '99', '100 个刻度一个周期'],
       ['CCMR1/2', '(6<<n) | (1<<(n-1))', 'PWM 模式 1 + 预装载使能'],
       ['CCER', 'CC1E|CC2E|CC3E|CC4E', '四个通道输出使能'],
       ['CCR1~4', '0~100', '占空比，也就是速度']])

h2('1.7 本章面试问答')
ans('"72MHz 怎么变成 10kHz PWM？" → "PSC 72 分频得 1MHz，ARR=99 即 100 个计数一个周期，1MHz÷100=10kHz；CCR 决定一个周期里高电平占多少。"')
ans('"为什么改 CCR 不会把输出打出毛刺？" → "CCMR 里开了预装载（OCxPE），新值先存进预装载寄存器，更新事件时才整体生效。"')

# ================= 第二章 串口 =================
doc.add_page_break()
h1('二、USART 串口原理（7.x）')

h2('2.1 串口是什么')
para('UART 是"异步串行通信"：两根线（TX 发、RX 收），没有时钟线，一位一位地传。因为没时钟线，双方必须事先约定好"每秒传多少位"——这就是波特率。')
ans('"串口是异步的，没有时钟线，收发双方靠约定的波特率对齐每位的时长；9600 就是每秒 9600 位。"')

h2('2.2 帧格式（顺序要记对）')
code('空闲(高) → 起始位(0,1位) → 数据位(5~9位) → 校验位(0或1位) → 停止位(1或2位) → 空闲(高)')
table(['段', '必须?', '电平/位数', '作用'],
      [['起始位', '必须', '0，1 位', '下降沿告诉对方"开始了"'],
       ['数据位', '必须', '常用 8 位，LSB 先发', '真正的数据'],
       ['校验位', '可选', '0 或 1 位', '奇偶校验检错（能力弱）'],
       ['停止位', '必须', '1，1 或 2 位', '一帧结束，回到空闲']])
para('本车配置 8N1 = 8 数据位 + 无校验 + 1 停止位 → 每字节共 1+8+1 = 10 位。')
code('9600 bit/s ÷ 10 位/字节 = 960 字节/s\n→ 每字节约 1.04 ms')
para('这个"1 字节≈1ms"是后面所有丢数据分析的基准。')

h2('2.3 收发硬件：移位寄存器 + 一个字节的缓冲')
code('发送：CPU写TDR(1格) → 移位寄存器一位一位移出 → TX 引脚\n接收：RX 引脚 → 移位寄存器拼齐8位 → RDR(1格) → CPU读走')
para('关键：TDR 和 RDR 都只有 1 格。只要 CPU 没及时读走 RDR，下一个字节到达时就把旧的覆盖掉，同时置 ORE（过载错误）标志——这就是丢数据的硬件根源。')
ans('"串口收发都只有 1 字节缓冲（RDR 一格），MCU 必须在下个字节到达前读走，否则覆盖并置 ORE。所以要不丢数据，必须用中断或 DMA 快速把数据搬走。"')

h2('2.4 三个状态位（名字就是答案）')
table(['位', '全称', '=1 表示', '=0 表示'],
      [['TXE', 'TX data register Empty', 'TDR 空了，可以写下一个', 'TDR 忙'],
       ['TC', 'Transmission Complete', '整个字节真正发完了（含停止位）', '还在移位'],
       ['RXNE', 'RX data register Not Empty', 'RDR 有数据，可以读', 'RDR 空']])
para('记忆：TXE 的 E=Empty，1 表示空；RXNE 的 NE=Not Empty，1 表示有数据。TXE 管"缓冲空不空"，TC 管"字节发完没"，是两个阶段。')

h2('2.5 阻塞与非阻塞')
table(['函数', '行为', 'timeout 参数'],
      [['HAL_UART_Transmit', '阻塞：等发完（或超时）才返回', '有，第 4 个参数'],
       ['HAL_UART_Transmit_IT', '写进 TDR 立刻返回，发完由中断通知', '无'],
       ['HAL_UART_Transmit_DMA', '交给 DMA 搬运，CPU 不管', '无'],
       ['HAL_UART_Receive', 'timeout=0：查一下立刻返回；HAL_MAX_DELAY：死等', '有，决定等多久']])
para('返回状态码：HAL_OK(0) 成功、HAL_TIMEOUT(3) 超时、HAL_ERROR(1) 硬件错误、HAL_BUSY(2) 忙。'
     '超时不是崩溃，是"正常返回一个没收到的结果"——不检查返回值，就会把旧数据当新数据重复处理。')

h2('2.6 为什么会丢数据（本车真实案例）')
code('连续发"FF"的时间线（9600，每字节约1ms）：\n 0ms   手机上发 F\n 0ms   硬件收进 RDR，RXNE=1\n 0ms   CPU 读走 F，开始回显（阻塞发送，约1ms）\n 1ms   手机发第二个 F → 硬件收进 RDR\n 2ms   第三个 F 到达，RDR 里的第二个 F 还没被读 → 覆盖 → ORE → 丢')
para('结论：丢数据的不是"发送覆盖接收"，而是"回显占用了 CPU 读 RDR 的时间"。RDR 只有一格，CPU 一走神就覆盖。')
para('解法从轻到重：① 关回显（止血）；② 接收改中断 + 环形缓冲（根治）；③ DMA + 空闲中断（最专业）。')
ans('"我原来的轮询接收会丢字节，定位到是回显阻塞 + RDR 只有一格 + ORE 过载。改进方案是串口中断接收，每个字节自动进环形缓冲，主循环有空再处理。"')

h2('2.7 行接收（ReadLine）的原理与坑')
bullet('为什么要等换行：用 \\n 当"一帧结束"的标记，收齐一行再交给上层处理。', '1. ')
bullet('\\r\\n 两种行尾：Windows 风格是 \\r\\n 两个字节，收到 \\r 后要把后面的 \\n 也读走（消耗掉），否则它会成为下一行的第一个字符。', '2. ')
bullet('HAL_MAX_DELAY 的后果：对方不发换行就永远等，程序"卡死"——串口助手必须勾"发送新行"。', '3. ')
bullet('有限超时 + 检查返回值：超时就返回已收到的部分；不检查返回值会把旧数据重复处理。', '4. ')

h2('2.8 重定向 printf（调车神器）')
code('int fputc(int ch, FILE *f)\n{\n    HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, 10);\n    return ch;\n}\n// 之后就能 printf("speed=%d\\r\\n", g_speed);')

# ================= 第三章 中断 =================
doc.add_page_break()
h1('三、中断原理（10.1~10.4，正在学）')

h2('3.1 中断是什么：一种"打断"')
para('轮询：你每隔 10 秒去门口看一眼有没有快递。')
para('中断：门铃一响你就去开门。')
para('中断就是硬件事件发生时，**主动打断** CPU 正在执行的程序，先处理这件事，处理完再回来接着干。')
table(['', '轮询', '中断'],
      [['CPU 占用', '一直问"来了吗"，浪费', '没事时不占用'],
       ['及时性', '取决于轮询周期，可能漏', '来了立刻响应'],
       ['代码结构', '简单，全塞主循环', '被打断，要注意共享变量']])
ans('"中断是硬件事件主动打断 CPU，先执行中断服务函数再恢复原程序；相比轮询，它响应及时、不浪费 CPU，适合串口这种随时可能来数据的场合。"')

h2('3.2 中断响应过程：现场保护')
code('CPU 正在执行主程序\n   ↓ 事件发生（如 RXNE=1）\n① 执行完当前指令\n② 硬件自动"保存现场"：把 PC、PSR 等关键寄存器压栈\n③ 查向量表，找到这个中断对应的函数地址\n④ 跳过去执行中断服务函数（ISR）\n⑤ 恢复现场：把寄存器弹出\n⑥ 回到被打断的地方，继续执行')
para('"保存现场"就是"走之前把手上的活记下来，回来还能接着干"。你学的 10.6/10.7 会展开讲压栈细节。')

h2('3.3 中断向量表（10.2）')
para('向量表 = 一张目录，固定放在 Flash 起始处（0x08000000 被映射到 0x00000000）。里面按顺序存着每个中断号对应的函数入口地址。')
code('向量表（简化）：\n  [0]  初始 MSP\n  [1]  Reset_Handler\n  [2]  NMI_Handler        ← 异常\n  [3]  HardFault_Handler\n  ...\n  [16] WWDG_IRQHandler    ← 外设中断从 16 号开始\n  [17] PVD_IRQHandler\n  ...')
para('启动文件（startup_stm32f103xb.s）里每个处理函数都是"弱定义"（weak）：默认是个死循环空函数。你在 C 里定义一个同名函数，链接器会用你的覆盖默认的——这就是"写中断服务函数"的本质。')

h2('3.4 中断号与异常编号（10.3）')
table(['类别', '编号', '例子'],
      [['内核异常', '负数（-14 ~ -1）', 'Reset、NMI、HardFault、SysTick'],
       ['外设中断', '0 起步（IRQn）', 'EXTI0、USART1、TIM3']])
para('异常编号在前，向量表里外设中断从第 16 项开始（因为前 16 项留给内核）。所以"中断号 + 16 = 向量表下标"。')
ans('"向量表前 16 项是内核异常（Reset、HardFault、SysTick 等），外设中断从第 16 项开始，中断号加 16 就是它在向量表里的位置。"')

h2('3.5 NVIC：谁能打断谁（10.4，当前这节）')
para('NVIC = 嵌套向量中断控制器，是内核的一部分，负责管理所有中断的"开关"和"排队"。')
h3('优先级：数值越小，优先级越高')
para('STM32F103 用 4 位表示优先级（0~15）。0 是最高优先级。')
h3('抢占优先级 vs 响应优先级')
table(['', '抢占优先级（Preemption）', '响应优先级（Sub）'],
      [['作用', '能否打断正在执行的 ISR', '同时挂起时谁先执行'],
       ['规则', '高的可以打断低的', '只在"同时来到"时比较'],
       ['限制', '—', '不能互相打断（同抢占级内排队）']])
para('优先级分组就是决定"这 4 位里，几位给抢占、几位给响应"——比如 2+2 分组：高 2 位抢占、低 2 位响应。')
code('例子：\n  中断A：抢占 1、响应 0\n  中断B：抢占 2、响应 0\n  → A 正在执行时，B 来了：B 不能打断 A（抢占优先级更低）\n  → A 执行完，B 才执行')
ans('"优先级数值越小越高；抢占优先级决定能不能打断正在执行的中断，响应优先级只在同时挂起时决定先后，不能互相打断。分组决定 4 位里几位给抢占。"')

h2('3.6 用中断的四条规矩')
bullet('ISR 要短：里面别延时、别做耗时计算，重活丢给主循环（标志位/缓冲区）。', '① ')
bullet('共享变量加 volatile：ISR 和主循环都访问的变量，不加会读到旧值。', '② ')
bullet('进 ISR 先清标志位：不清的话，退出后会立刻再次触发（死循环）。', '③ ')
bullet('不要在 ISR 里调用 HAL_Delay 或阻塞函数：HAL_Delay 靠 SysTick，优先级往往比外设低，会卡死。', '④ ')

h2('3.7 你车上哪里该用中断')
table(['场景', '现状', '改进'],
      [['串口接收', '主循环轮询，连续收会丢字节', 'USART 接收中断 + 环形缓冲（10.16~10.18）'],
       ['机械臂动作', '阻塞 3~4 秒，主循环卡死', '拆状态机，每轮推进一步'],
       ['10ms 循迹周期', 'HAL_GetTick 轮询计时', '定时器更新中断，节拍更硬'],
       ['HAL_Delay 原理', '阻塞等待 SysTick 计数', '10.14 会讲，对应"为什么不能滥用"']])

h2('3.8 本章面试问答')
ans('"中断进来时 CPU 干了什么？" → "执行完当前指令，硬件自动把 PC/PSR 等压栈保存现场，查向量表跳到 ISR，执行完弹栈恢复，回到断点继续。"')
ans('"抢占和响应优先级区别？" → "抢占决定能否打断正在执行的 ISR；响应只在同时挂起时排序，不能互相打断。"')
ans('"为什么中断里不能延时？" → "ISR 会阻塞同优先级及更低优先级的中断，HAL_Delay 又依赖 SysTick，容易形成死等；耗时操作应丢给主循环。"')

# ================= 第四章 串联 =================
doc.add_page_break()
h1('四、三块原理怎么串起来')
code('定时器（产生节拍）\n    ↓ 每 10ms 触发一次更新中断\n中断（在时间点执行代码）\n    ↓ 中断里读取串口收到的字节\n串口（和外界交换数据）\n    ↓ 字节进环形缓冲\n主循环（有空时处理）')
para('你的车以后就是这个结构：TIM 更新中断做 10ms 循迹节拍，USART 中断收指令，主循环处理逻辑。三块原理正好对应速腾第一档的三门课。')

# ================= 第五章 速记 =================
h1('五、数字速记卡')
table(['项目', '数值', '一句话'],
      [['系统时钟', '72 MHz', 'PLL 倍频而来'],
       ['电机 PWM', '10 kHz', '72MHz÷72÷100'],
       ['占空比精度', '1%', 'ARR=99；ARR=899 可到 0.11%'],
       ['限速', '80%', '280rpm 电机约 0.94 m/s'],
       ['舵机 PWM', '50 Hz / 0.5~2.5ms', '20ms 周期，脉宽定角度'],
       ['串口', '9600 8N1', '10 位/字节，每字节约 1.04ms'],
       ['RDR/TDR', '各 1 字节', '不读走就覆盖，置 ORE'],
       ['状态位', 'TXE=1 空 / TC=1 发完 / RXNE=1 有数据', '名字里带答案'],
       ['NVIC 优先级', '4 位，0~15', '数值越小优先级越高'],
       ['向量表', '外设中断从第 16 项开始', '中断号+16=下标'],
       ['循迹周期', '10 ms', '每秒修正 100 次']])

# ================= 第六章 下一步 =================
h1('六、下一步（10.5 之后）')
h3('继续学（按速腾第一档）')
table(['课节', '内容', '为什么'],
      [['10.5', '优先级分组示意图', '把 NVIC 用熟'],
       ['10.6~10.7', '现场保护与恢复', '面试高频'],
       ['10.9~10.12', 'EXTI、标志位清除', '外部中断 + 常见坑'],
       ['10.14', 'HAL_Delay 原理', '解释机械臂阻塞'],
       ['10.16~10.18', 'USART 中断接收', '直接改掉丢字节']])
h3('边学边改（做完就是二面素材）')
bullet('把 uart_cmd_poll 的轮询接收改成中断 + 环形缓冲。', '① ')
bullet('用 10.14 的结论解释机械臂 4 秒阻塞，写进面试答法。', '② ')
bullet('把 10ms 循迹周期从 HAL_GetTick 改成 TIM 更新中断（有余力）。', '③ ')
h3('自测问题（能不看笔记答出来就算过）')
bullet('72MHz 怎么变成 10kHz PWM？', '□ ')
bullet('PWM 模式 1 的占空比和 CCR 是什么关系？', '□ ')
bullet('预装载/影子寄存器解决什么问题？', '□ ')
bullet('串口一帧有哪几段？8N1 几位？每字节多少毫秒？', '□ ')
bullet('TXE、TC、RXNE 分别什么时候是 1？', '□ ')
bullet('为什么会丢字节？和 RDR 有什么关系？', '□ ')
bullet('中断响应时 CPU 做了什么？', '□ ')
bullet('抢占优先级和响应优先级的区别？', '□ ')
bullet('ISR 里为什么不能延时？', '□ ')

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('—— 原理懂了，剩下的就是动手改 ——'); set_zh(r, size=10.5, color=(0x88,0x88,0x88))

out = r'C:\Users\Stephen coast\Desktop\STM32原理笔记_定时器串口中断.docx'
doc.save(out)
print('已生成:', out)
