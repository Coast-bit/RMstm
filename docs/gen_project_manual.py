# -*- coding: utf-8 -*-
"""生成《工程从零讲解（面试版）》Word 文档 → 桌面"""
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
    p = doc.add_heading(level=1); set_zh(p.add_run(t), size=15, bold=True, color=(0xB3, 0x26, 0x1E)); return p


def h2(t):
    p = doc.add_heading(level=2); set_zh(p.add_run(t), size=12.5, bold=True, color=(0x1F, 0x4E, 0x79)); return p


def h3(t):
    p = doc.add_heading(level=3); set_zh(p.add_run(t), size=11, bold=True, color=(0x33, 0x33, 0x33)); return p


def para(t, bold=False, color=None, size=10.5):
    p = doc.add_paragraph(); set_zh(p.add_run(t), size=size, bold=bold, color=color); return p


def bullet(t, prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if prefix:
        set_zh(p.add_run(prefix), size=10.5, bold=True, color=(0xB3, 0x26, 0x1E))
    set_zh(p.add_run(t), size=10.5); return p


def code(t):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(t); r.font.name = 'Consolas'
    r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
    r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x12); return p


def tip(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.15)
    set_zh(p.add_run('一句话记住：'), size=10.5, bold=True, color=(0x2E, 0x7D, 0x32))
    set_zh(p.add_run(t), size=10.5); return p


def warn(t):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.15)
    set_zh(p.add_run('注意：'), size=10.5, bold=True, color=(0xB3, 0x26, 0x1E))
    set_zh(p.add_run(t), size=10.5); return p


def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Light Grid Accent 1'
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        set_zh(c.paragraphs[0].add_run(htxt), size=10, bold=True, color=(0xFF, 0xFF, 0xFF))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            set_zh(cells[i].paragraphs[0].add_run(str(v)), size=9.5)
    doc.add_paragraph(); return t


def qa(q, a_lines):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8)
    set_zh(p.add_run('Q：' + q), size=10.5, bold=True, color=(0xB3, 0x26, 0x1E))
    p = doc.add_paragraph()
    set_zh(p.add_run('A：'), size=10.5, bold=True, color=(0x2E, 0x7D, 0x32))
    for line in a_lines:
        if line.startswith('  '):
            pp = doc.add_paragraph(); pp.paragraph_format.left_indent = Inches(0.3)
            r = pp.add_run(line.strip()); r.font.name = 'Consolas'
            r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
            r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x12)
        else:
            pp = doc.add_paragraph(); pp.paragraph_format.left_indent = Inches(0.3)
            set_zh(pp.add_run(line), size=10.5)


last_is_code_flag = [False]

# ================= 封面 =================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n\n\n工程从零讲解'), size=30, bold=True, color=(0x1A, 0x1A, 0x1A))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('从空工程到会循迹、会夹球的小车'), size=14, color=(0xB3, 0x26, 0x1E))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n面向面试：每一行代码为什么这么写\n自定义函数命名 · HAL 函数用法 · 参数取舍'), size=11.5, color=(0x55, 0x55, 0x55))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n工程：RMstem（STM32F103C8T6 + HAL + 麦克纳姆轮 + 4 路循迹 + 4 自由度机械臂）'), size=9.5, color=(0x88, 0x88, 0x88))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n2026-12-09'), size=10, color=(0x88, 0x88, 0x88))
doc.add_page_break()

# ================= 第0章 怎么用 =================
h1('零、这份文档怎么用')
para('面试官问"你的工程是怎么写的"，他想听的不是"我用了 HAL 库"，而是三件事：')
bullet('你知道手里这堆代码的每一块在干什么（数据从哪来、到哪去）', '① ')
bullet('你知道每个数值为什么是那个数（ARR=99、TRACK_W_K=8 不是抄来的）', '② ')
bullet('你知道自己方案的边界在哪（哪些没做、为什么没做）', '③ ')
para('所以这份文档从头到尾按"我在工位上重新做一遍这个项目"的顺序写：先建工程，再一个个外设配，再一个个功能调，最后把命名、参数、坑全部摊开。')
tip('面试前只来得及看两章的话，看第八章（命名规则）和第九章（面试问答）。')

# ================= 第一章 =================
doc.add_page_break()
h1('一、一分钟看懂整个工程')
h2('1.1 一句话概括')
para('一块 STM32F103C8T6 通过 USART1 接收手机蓝牙发来的单字节指令，把指令翻译成三类动作：给 TIM3 的四路 PWM 配方向电平去驱动四个麦克纳姆轮；给 TIM2 的四路 PWM 改脉宽去摆四个舵机；读 PA4/PA5/PA8/PA11 四个循迹探头做比例控制自动跑黑线。')
para('全程只有一个 while(1) 主循环，没有 RTOS。所有"同时进行"的事情，靠 HAL_GetTick() 的毫秒时间戳切成时间片轮流做。')

h2('1.2 程序主干：main() 只做五件事')
code("""int main(void)
{
    HAL_Init();            // ① 初始化 HAL 库 + SysTick(1ms 节拍)
    SystemClock_Config();  // ② 把系统时钟提到 72MHz
    MX_GPIO_Init();        // ③ CubeMX 生成的 GPIO 初始化
    MX_USART1_UART_Init(); // ④ CubeMX 生成的串口初始化(9600-8-N-1)

    motor_init();          // ⑤ 我自己写的三个模块初始化
    uart_cmd_init();       //    (uart_cmd_init 内部又调 track_init / servo_init)

    while (1)
    {
        uart_cmd_poll();   // ⑥ 永不返回：收指令、跑循迹、推机械臂
    }
}""")
para('关键点：main 之后什么都不做了，所有逻辑都在 uart_cmd_poll() 里。这叫"一个超级循环（super loop）"，是裸机程序最常见的结构。')
warn('为什么没有 delay？主循环一圈只要几微秒。任何"等一会儿"的需求都必须是"HAL_GetTick() 到点了没有"，绝不能用 HAL_Delay() 干等——一 Delay 就把收指令、看探头全停了。这个原则贯穿整个工程，第七章那个把自己舵机烧掉的 bug 就是违反了它。')

h2('1.3 文件地图：哪些是生成的，哪些是我写的')
para('这是面试第一个可能被问到的点——"你怎么组织工程"。答案是分成两类文件：')
table(['文件', '谁写的', '职责', '能不能随便改'],
      [['main.c / main.h', 'CubeMX 生成', '时钟、GPIO、串口初始化，主循环', '只能在 USER CODE 区改'],
       ['stm32f1xx_hal_msp.c', 'CubeMX 生成', '外设的"底层资源"：时钟使能、引脚、NVIC', '同上'],
       ['stm32f1xx_it.c', 'CubeMX 生成', '中断服务函数', '同上（回调要写在别处）'],
       ['stm32f1xx_hal_conf.h', 'CubeMX 生成', '决定编译哪些 HAL 模块', '不用改'],
       ['Drivers/ ...', 'ST 官方库', 'HAL 驱动本身', '绝对不改'],
       ['motor.c / motor.h', '我写的', '电机 PWM + 方向 + 麦轮解算', '随意改'],
       ['servo.c / servo.h', '我写的', '舵机 PWM + 角度换算', '随意改'],
       ['track.c / track.h', '我写的', '循迹探头读取 + 偏差计算', '随意改'],
       ['uart_cmd.c / uart_cmd.h', '我写的', '指令解析 + 主循环调度 + 机械臂逻辑', '随意改']])
tip('一句话：CubeMX 管"硬件怎么通电、引脚怎么复用"，我自己的 .c 管"通电之后怎么动"。')

h2('1.4 引脚总表（背下来，面试让画接线图直接写）')
table(['引脚', '功能', '所属外设', '接到哪'],
      [['PA0', '舵机 1 肩', 'TIM2_CH1', 'MG90S 信号线'],
       ['PA1', '舵机 2 肘', 'TIM2_CH2', 'SG90 信号线'],
       ['PA2', '舵机 3 夹爪', 'TIM2_CH3', 'SG90 信号线'],
       ['PA3', '舵机 4 底座', 'TIM2_CH4', 'MG90S 信号线'],
       ['PA4', '循迹 S1', 'GPIO 输入', 'TCRT5000 DO'],
       ['PA5', '循迹 S2', 'GPIO 输入', 'TCRT5000 DO'],
       ['PA6', '电机 M1 PWM', 'TIM3_CH1', 'L298N ENA'],
       ['PA7', '电机 M2 PWM', 'TIM3_CH2', 'L298N ENB'],
       ['PA8', '循迹 S3', 'GPIO 输入', 'TCRT5000 DO'],
       ['PA9', 'USART1_TX', 'USART1', '蓝牙模块 RX'],
       ['PA10', 'USART1_RX', 'USART1', '蓝牙模块 TX'],
       ['PA11', '循迹 S4', 'GPIO 输入', 'TCRT5000 DO'],
       ['PB0', '电机 M3 PWM', 'TIM3_CH3', 'L298N ENC(第二片)'],
       ['PB1', '电机 M4 PWM', 'TIM3_CH4', 'L298N END'],
       ['PB5/PB6', 'M1 方向', 'GPIO 输出', 'L298N IN1/IN2'],
       ['PB7/PB8', 'M2 方向', 'GPIO 输出', 'L298N IN3/IN4'],
       ['PB9/PB10', 'M3 方向', 'GPIO 输出', '第二片 IN1/IN2'],
       ['PB11/PB12', 'M4 方向', 'GPIO 输出', '第二片 IN3/IN4'],
       ['PC13', '板载 LED', 'GPIO 输出', '亮=在动 灭=停止']])
para('为什么这么选？三条原则：① 避开 PA13/PA14（SWD 调试口，占了就不能下载程序）② 避开 PD0/PD1（晶振脚）③ 同一功能的引脚尽量挨着，方便理线。')

h2('1.5 参数总表（被问到"这个数怎么定的"就查这里）')
table(['参数', '值', '在哪', '为什么是这个值'],
      [['系统时钟', '72 MHz', 'main.c SystemClock_Config', 'F103 的最高主频；HSE 8MHz × PLL9'],
       ['TIM3 PSC / ARR', '71 / 99', 'motor.c', '72M/72=1MHz，再 /100=10kHz，CCR 正好等于占空比百分数'],
       ['TIM2 PSC / ARR', '71 / 19999', 'servo.c', '72M/72=1MHz，再 /20000=50Hz，CCR 单位正好是 1us'],
       ['舵机脉宽', '1000~2000 us', 'servo.c angle_to_ccr', 'SG90/MG90S 标准行程，超了会顶死烧毁'],
       ['MAX_SPEED_PERCENT', '80 %', 'motor.h', '留 20% 余量给 PID/弯道叠加，也防 L298N 过热'],
       ['TRACK_SPEED', '70 %', 'uart_cmd.c', '实测 80% 过弯易冲线，先用 70 保稳'],
       ['TRACK_W_K', '8', 'uart_cmd.c', '误差最大 ±3，×8 得 ±24，能拐过来又不至于画龙'],
       ['TRACK_W_MAX', '45 %', 'uart_cmd.c', '转向量上限，防止原地打转'],
       ['TRACK_LOST_TIMEOUT', '800 ms', 'uart_cmd.c', '丢线后最多找 0.8 秒，再找不到就停车'],
       ['ARM_STEP_MS', '80 ms', 'uart_cmd.c', '手动操作时约 25°/s，人的反应跟得上'],
       ['CMD_TIMEOUT_MS', '30000 ms', 'uart_cmd.c', '手机掉了 30 秒才停车（调试时不想被误停）'],
       ['串口波特率', '9600', 'main.c', '蓝牙模块默认值，稳；再高也没必要']])

# ================= 第二章 =================
doc.add_page_break()
h1('二、从空工程开始：CubeMX 到底做了什么')
h2('2.1 我建工程时的五个步骤')
table(['步骤', '在哪点', '具体选了什么'],
      [['① 选芯片', '新建工程', 'STM32F103C8Tx（LQFP48，64KB Flash / 20KB RAM）'],
       ['② 选时钟源', 'RCC', 'HSE 选 Crystal/Ceramic Resonator（外部 8MHz 晶振）'],
       ['③ 选调试口', 'SYS → Debug', 'Serial Wire（只留 SWD 两线，把 PA15/PB3/PB4 还给 GPIO）'],
       ['④ 开外设', 'Pinout 视图', 'USART1 异步模式；TIM2 无、TIM3 无（我自己写）'],
       ['⑤ 生成', 'Project Manager', 'Toolchain = STM32CubeIDE/Makefile，勾"只复制必要库文件"']])
para('这里有个我后来才明白的点：TIM2/TIM3 我在 CubeMX 里根本没开。原因是 CubeMX 生成的定时器初始化要经过一堆 HAL 结构体，参数分散；而 PWM 寄存器只有 5 个（PSC/ARR/CCMR/CCER/CR1），直接写寄存器反而更直观、更快，也更容易讲清楚。代价是：改频率必须改代码而不是点鼠标（这也是你问"要不要回 CubeMX 改 ARR"的答案——不用）。')

h2('2.2 时钟树：72MHz 是怎么凑出来的')
para('F103 内部只有 8MHz 的 HSI 和最高 72MHz 的 PLL。想跑 72MHz，标准做法是用外部 8MHz 晶振（HSE）过 PLL 九倍频：')
code("""HSE 8MHz ──► PLL ×9 ──► SYSCLK 72MHz
                              │
              ┌───────────────┼────────────────┐
            AHB /1          APB1 /2          APB2 /1
            HCLK 72MHz      PCLK1 36MHz      PCLK2 72MHz
                              │                │
                          TIM2/TIM3         USART1
                          (实际 72MHz)      (36→72? 不,USART1在APB2=72M)""")
para('对应代码（CubeMX 生成，不用背，但要能指着说）：')
code("""RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
RCC_OscInitStruct.HSEState       = RCC_HSE_ON;
RCC_OscInitStruct.PLL.PLLMUL     = RCC_PLL_MUL9;      // ×9
HAL_RCC_OscConfig(&RCC_OscInitStruct);

RCC_ClkInitStruct.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
RCC_ClkInitStruct.AHBCLKDivider  = RCC_SYSCLK_DIV1;   // 72
RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;     // 36
RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;     // 72
HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2);""")
warn('FLASH_LATENCY_2 是什么意思？72MHz 已经超过 Flash 40MHz 的读取能力，必须插 2 个等待周期，否则 CPU 取指令会读到错的数据直接跑飞。这个参数是 ST 手册规定的搭配，不用算，但被问到要能说出"Flash 跟不上主频所以要等"。')

h2('2.3 最容易答错的一题：APB1 是 36MHz，为什么 TIM2 是 72MHz？')
para('因为 ST 在定时器前面加了一个自动倍频器：只要 APB 预分频系数 ≠ 1，定时器时钟就自动 ×2。')
code("""APB1 预分频 = /2  →  TIM2/TIM3/TIM4 时钟 = PCLK1 × 2 = 36 × 2 = 72 MHz
APB2 预分频 = /1  →  TIM1 时钟 = PCLK2 × 1 = 72 MHz""")
tip('口诀：分频系数等于 1，定时器就是总线频率；不等于 1，定时器 = 总线频率 × 2。所以你算 PSC 时永远按 72MHz 算，不用管 APB1 是不是 36。')

h2('2.4 生成代码的四层结构（被问"CubeMX 生成的代码能改吗"就答这个）')
table(['层', '典型内容', '谁负责', '改法'],
      [['初始化调用', 'main() 里 MX_GPIO_Init() 等', 'CubeMX', '不手改，重新生成会覆盖'],
       ['外设参数', 'MX_USART1_UART_Init() 里填 huart1.Init.*', 'CubeMX', '同上'],
       ['底层资源 MSP', 'hal_msp.c：开时钟、配引脚、设 NVIC', 'CubeMX', '同上'],
       ['中断入口', 'it.c：USART1_IRQHandler → HAL_UART_IRQHandler', 'CubeMX', '同上'],
       ['我的代码', 'USER CODE BEGIN / END 之间的所有东西', '我', '随便写，重新生成会保留']])
para('工程里到处都是这样的夹心：')
code("""/* USER CODE BEGIN 2 */
  motor_init();          // ← 这段在重新生成后依然存在
  uart_cmd_init();
/* USER CODE END 2 */""")
warn('面试官可能会问"如果重新用 CubeMX 生成，你的代码会丢吗？"——答：写在 USER CODE 区里的不会丢，写在区外的会被覆盖。所以板载 LED 闪烁、motor_init 这些调用我都放在 USER CODE 2 里。')

h2('2.5 GPIO 初始化的"三段式"模板')
para('这是整个 HAL 库里最通用的写法，学会一套，所有外设都是一个味道。以 PC13 小灯为例（main.c 的 MX_GPIO_Init）：')
code("""GPIO_InitTypeDef GPIO_InitStruct = {0};   // ① 准备一张空白配置单

__HAL_RCC_GPIOC_CLK_ENABLE();             // ② 给这个端口的"电"打开

GPIO_InitStruct.Pin   = GPIO_PIN_13;      // ③ 在配置单上逐项打勾
GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;   // 推挽输出
GPIO_InitStruct.Pull  = GPIO_NOPULL;
GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;

HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);   // ④ 把配置单交给 HAL 去执行""")
para('四个字段的意思：')
table(['字段', '可选值', '含义'],
      [['Pin', 'GPIO_PIN_x，可用 | 组合', '要配哪几个脚'],
       ['Mode', 'OUTPUT_PP / OUTPUT_OD / INPUT / ANALOG / AF_PP / IT_RISING ...', '这个脚是输入还是输出、要不要复用给外设'],
       ['Pull', 'NOPULL / PULLUP / PULLDOWN', '内部上拉下拉电阻（输入时才有效）'],
       ['Speed', 'LOW / MEDIUM / HIGH', '输出翻转速度，越高功耗越大、干扰越大']])
warn('第②步最容易忘。时钟没开，后面 HAL_GPIO_Init 写寄存器是"写进空气"——不报错，但引脚就是不动。这是新手第一大坑：现象是"程序跑了，灯不亮"。')

h2('2.6 三条铁律')
bullet('不改 Drivers 目录，不改 USER CODE 之外生成的代码。', '铁律一：')
bullet('配外设永远先开时钟，再配引脚，再初始化外设本体。', '铁律二：')
bullet('引脚一旦被 CubeMX 分配，就在 .ioc 里改；手写模块里的引脚（PA6 等）自己保持一致。', '铁律三：')

# ================= 第三章 =================
doc.add_page_break()
h1('三、PWM 与电机：车怎么动起来')
h2('3.1 PWM 用一句话讲')
para('PWM 就是"用开关电源的方式调平均电压"：以很快的速度开开关关，开的时间占比（占空比）越大，电机拿到的平均电压越高，转得越快。')
code("""周期 T ──────────┐
高电平  ┌────────┐│      ┌────────┐
        │        ││      │        │
低电平  ┘        └┘      ┘        └─
        |<- ton ->|        占空比 = ton / T""")
para('两个参数各自管一件事：')
bullet('频率：开关多快。电机选 10kHz——人耳听不见（高于 20kHz 更好但 L298N 跟不上），也不会让电机一顿一顿。', '① ')
bullet('占空比：平均电压多高。0% = 不转，100% = 全速。', '② ')

h2('3.2 三个公式（面试必背）')
code("""计数频率 f_CNT = 72MHz / (PSC + 1)
PWM 频率 f_PWM = f_CNT / (ARR + 1)
占空比   duty  = CCR / (ARR + 1)""")
para('举例套进本工程：')
code("""PSC = 71  → f_CNT = 72MHz / 72   = 1MHz        (每个计数 1us)
ARR = 99  → f_PWM = 1MHz  / 100  = 10kHz       (周期 100us)
CCR = 60  → duty  = 60 / 100     = 60%""")
tip('为什么选 ARR=99？因为它让"1 个 CCR 计数 = 1% 占空比"。CCR 写 60 就是 60%，写 30 就是 30%，代码里所有速度值（-100~100）不用做任何换算直接写进 CCR。这是设计，不是巧合。')

h2('3.3 TIM3 初始化逐行讲（motor.c 第 63~79 行）')
code("""TIM3->CR1   = 0;              // 先把定时器停掉，改参数更安全
TIM3->PSC   = 72 - 1;         // 预分频：72 分频 → 1MHz
TIM3->ARR   = 100 - 1;        // 自动重装：计到 99 归零 → 10kHz
TIM3->CNT   = 0;              // 计数器清零，从 0 开始

TIM3->CCMR1 = (6u << 4)  | (1u << 3)      // CH1：PWM 模式1 + 预装载
            | (6u << 12) | (1u << 11);    // CH2
TIM3->CCMR2 = (6u << 4)  | (1u << 3)      // CH3
            | (6u << 12) | (1u << 11);    // CH4

TIM3->CCR1 = 0; TIM3->CCR2 = 0; TIM3->CCR3 = 0; TIM3->CCR4 = 0;

TIM3->CCER  = TIM_CCER_CC1E | TIM_CCER_CC2E
            | TIM_CCER_CC3E | TIM_CCER_CC4E;   // 四个通道输出使能

TIM3->CR1   = TIM_CR1_ARPE | TIM_CR1_CEN;  // 开自动重装预装载 + 启动""")
para('逐项解释：')
table(['寄存器/位', '值', '含义'],
      [['PSC', '71', '预分频器。72MHz 除以 (71+1)=72，得到 1MHz 的计数节拍'],
       ['ARR', '99', '自动重装值。数到 99 回 0，一个周期 100 个计数 = 100us'],
       ['CCMR1 bits[6:4]', '110', 'OC1M=PWM 模式 1：计数值小于 CCR 时输出高电平'],
       ['CCMR1 bit3', '1', 'OC1PE=预装载使能：新 CCR 值等周期结束才生效，不会出现半截脉冲'],
       ['CCMR1 bits[14:12]', '(6)', 'OC2M，CH2 同上'],
       ['CCER bits 0/4/8/12', '1', 'CC1E/CC2E/CC3E/CC4E：每个通道的"门"，不开就没有波形'],
       ['CR1 bit7', 'ARPE', 'ARR 也走影子寄存器，运行中改 ARR 下个周期才生效'],
       ['CR1 bit0', 'CEN', '启动计数器。置 1 之后 PWM 才开始输出']])
warn('顺序很讲究：先 CR1=0 停表 → 配 PSC/ARR/CNT → 配通道 → 最后 CR1 启动。如果运行中改 PSC，计数器会立刻按新频率走，可能出现一个超长或超短的周期，电机"咔"一下。')

h2('3.4 L298N 的三个坑（全踩过）')
table(['现象', '原因', '解法'],
      [['电机一直全速转，PWM 完全没效果', 'ENA/ENB 上的跳线帽没拔，使能脚被拉死在 5V', '拔掉跳线帽，把 PWM 接到 ENA/ENB'],
       ['程序在跑，电机不转但芯片发烫', '单片机 GND 和 L298N GND 没接一起，信号没参考地', '所有 GND 必须连在一起'],
       ['四个轮子转向和预期相反', '电机线接反或左右装反', '电机两根线对调；或在 mecanum() 里把 vy/w 取负']])
para('L298N 的逻辑很简单：IN1/IN2 决定方向（一高一低正转，反过来反转，两个都低滑行），EN 决定转多快（PWM）。')

h2('3.5 motor.c 逐个函数讲')
h3('pwm_write —— 名字：pwm（模块） + write（动作）')
code("""static void pwm_write(int id, int duty)
{
    if (duty < 0)   duty = 0;
    if (duty > 100) duty = 100;
    *PWM_CCR[id] = (uint32_t)duty;
}""")
para('为什么是 static？因为它只在 motor.c 里用，外面不需要看见。命名上"动词 + 宾语"，一看就知道是"写 PWM 值"。')
para('PWM_CCR 是一个数组，元素存的是"四个 CCR 寄存器的地址"：')
code("""static volatile uint32_t *const PWM_CCR[4] =
    { &TIM3->CCR1, &TIM3->CCR2, &TIM3->CCR3, &TIM3->CCR4 };

// 于是 *PWM_CCR[id] = 60  就等价于  TIM3->CCR1 = 60（id=0 时）
// 好处：不用 switch(id)，一行搞定四个通道""")
para('volatile 的原因：这个地址指向的寄存器会被硬件随时改变/必须真的每次写入，不能被编译器缓存到寄存器里。')

h3('motor_init —— 名字：motor（模块） + init（初始化）')
para('五个步骤，任何外设初始化都逃不出这五步：')
code("""1) __HAL_RCC_GPIOA_CLK_ENABLE(); __HAL_RCC_TIM3_CLK_ENABLE();  开时钟
2) 配 PA6/PA7/PB0/PB1 为 GPIO_MODE_AF_PP（复用推挽，交给定时器） 配引脚
3) 配 PB5~PB12 为普通推挽输出，先全部拉低                     配方向脚
4) 写 TIM3 的 PSC/ARR/CCMR/CCER                              配定时器
5) CR1 = ARPE | CEN                                          启动""")

h3('motor_set —— 名字：motor（模块） + set（设置）')
para('做的事：先看正负决定方向脚，再把绝对值写进 CCR。分三支：')
code("""speed > 0  →  IN1=1, IN2=0（正转）
speed < 0  →  IN1=0, IN2=1（反转），PWM 写 |speed|
speed = 0  →  IN1=0, IN2=0（滑行停止，不是刹车）""")
para('限幅放在函数第一行，MAX_SPEED_PERCENT=80。')
warn('"滑行停止"和"刹车"不一样：两脚都低是断开电机（惯性滑行），两脚都高是短接电机绕组（立刻刹住）。本工程统一用滑行，好处是换向时电流冲击小，L298N 不容易热。')

h3('motor_all_stop —— 名字：motor（模块） + all（全部） + stop（停）')
code("""void motor_all_stop(void)
{
    for (int i = 1; i <= 4; i++) motor_set(i, 0);
}""")
para('封装成一个函数的意义：语义清晰。调用处写 motor_all_stop() 比写四行 motor_set(1,0) 更能表达"我要全停"，以后要改成"刹车停止"只改这一个地方。')

h2('3.6 麦克纳姆轮解算 mecanum()（这是整份文档最值钱的一段）')
para('麦轮的四个轮子各带 45° 小辊，能斜着推力。结果就是三个自由度（前后 vx、左右 vy、旋转 w）可以分别控制。四轮速度公式：')
code("""M1 左后 = vx + vy - w
M2 右后 = vx - vy + w
M3 左前 = vx - vy - w
M4 右前 = vx + vy + w""")
para('验算一下三种基本运动，就知道公式对不对：')
table(['动作', 'vx, vy, w', 'M1 左后', 'M2 右后', 'M3 左前', 'M4 右前', '检查'],
      [['前进', '+s, 0, 0', '+s', '+s', '+s', '+s', '四轮同向 ✓'],
       ['右移', '0, +s, 0', '+s', '-s', '-s', '+s', '左右两侧反向 ✓'],
       ['右转', '0, 0, +s', '-s', '+s', '-s', '+s', '左侧退右侧进 ✓']])
para('代码里的实际实现有两个细节：')
h3('细节一：为什么 w 的符号是"左转取负"')
para('这是实测出来的。装上车的接线是左右两侧的电机和理论镜像了，前进/后退不受影响（四个都正都对），但平移和旋转整体反了。处理办法是整体取一次镜像——把 vy 和 w 一起取负，等价于左右轮对调。代码里表现为 mecanum 的注释：')
code("""左转  w<0   → 左侧两轮后退、右侧两轮前进""")
para('所以上层循迹算出来的 w 要取负号：')
code("""/* e>0 表示线偏右，应当右转；而 mecanum 里 w>0 是左转 → 取负 */
w = -(int)e * TRACK_W_K;""")

h3('细节二：等比缩放（这条讲出来面试官会点头）')
code("""// 找四轮里绝对值最大的 peak
if (peak > MAX_SPEED_PERCENT)
{
    m1 = m1 * MAX_SPEED_PERCENT / peak;
    m2 = m2 * MAX_SPEED_PERCENT / peak;
    m3 = m3 * MAX_SPEED_PERCENT / peak;
    m4 = m4 * MAX_SPEED_PERCENT / peak;
}""")
para('为什么不直接让 motor_set 各自限幅？举个例子：vx=70, w=45 → 四个轮子是 25/115/25/115。如果各自砍到 80，就变成 25/80/25/80——比例不再满足公式，车会往一侧偏，走不成直线。')
para('等比缩放则变成 17/80/17/80，比例不变，车还是按规定方向走，只是整体慢了一点。')
tip('这就是"饱和限幅"与"等比缩放"的区别：控制量超出范围时，要保住比例，不能各砍各的。这句话可以直接用在面试。')

# ================= 第四章 =================
doc.add_page_break()
h1('四、舵机：机械臂怎么摆角度')
h2('4.1 舵机的通信方式只有一件事：脉宽')
para('舵机内部有控制芯片 + 电位器反馈，你只需要每 20ms 给它一个高脉冲，脉冲有多宽就转到多少度：')
code("""        │<1.0ms>│          0°    （转到最左）
20ms ┌─┐       ┌─┐
     │ │       │ │        1.5ms → 90°（中位）
     ┘ └───────┘ └────
        │<2.0ms>│          2.0ms → 180°（最右）""")
para('三个关键数字：')
bullet('周期 50Hz = 20ms：太快舵机会来不及反应，太慢会抖。', '① ')
bullet('脉宽 1~2ms：SG90 / MG90S 的标准行程。', '② ')
bullet('0.5~2.5ms：那是少数数字舵机（如 MG995 改装版）的量程，用在 SG90 上会顶到内部限位。', '③ ')

h2('4.2 为什么把 0.5~2.5ms 改成了 1~2ms（一次真实事故）')
para('最初照搬网上的公式写成 0.5~2.5ms，结果：肘部舵机一直嗡嗡响、发烫，最后烧了。原因很清楚：')
para('1~2ms 对应 0~180°，行程是 1ms 对应 180°。0.5~2.5ms 行程是 2ms 对应 180°，等于把同样的角度指令放大了一倍——舵机想转到的位置超出了它内部电位器的物理行程，于是电机一直顶在机械死点上，电流全变成热。')
tip('舵机"嗡嗡响 + 发烫 + 不动" = 堵转。堵转电流是空载的好几倍，几十秒就能烧线圈。凡遇到这个现象先检查脉宽范围和机械限位，别怀疑程序逻辑。')
para('修改后的换算：')
code("""static uint16_t angle_to_ccr(uint8_t angle)
{
    if (angle > 180) angle = 180;
    return (uint16_t)(1000 + (uint16_t)angle * 1000 / 180);
}
// 0°   → 1000us
// 90°  → 1000 + 500 = 1500us（中位不变）
// 180° → 2000us""")

h2('4.3 TIM2 初始化和 TIM3 的对照（同一个套路）')
table(['项目', 'TIM3（电机）', 'TIM2（舵机）'],
      [['PSC', '71', '71'],
       ['计数频率', '1 MHz（1 个计数 = 1us）', '1 MHz（1 个计数 = 1us）'],
       ['ARR', '99 → 10 kHz', '19999 → 50 Hz'],
       ['CCR 单位', '1% 占空比', '1 微秒'],
       ['输出引脚', 'PA6/PA7/PB0/PB1', 'PA0/PA1/PA2/PA3'],
       ['CCR 预装载', '开启（OCxPE=1）', '未开启（见 4.6）']])
para('为什么舵机的 ARR 不能动？因为整条换算链都建立在"1 个计数 = 1us"上：')
code("""ARR+1 = 20000 → 20000us = 20ms = 50Hz  ← 舵机协议要求的周期
脉宽 1500us   → CCR = 1500             ← 直接写微秒数，不用换算""")

h2('4.4 servo_set 和 servo_center_all')
code("""void servo_set(uint8_t id, uint8_t angle)
{
    if (id < 1 || id > 4) return;      // 参数保护
    if (angle > 180) angle = 180;      // 角度保护
    g_angle[id] = angle;               // 记下来，方便查询
    switch (id)
    {
    case 1: TIM2->CCR1 = angle_to_ccr(angle); break;
    ...
    }
}""")
para('命名：servo（模块）+ set（设置）；servo（模块）+ center（回中）+ all（全部）。模块前缀 + 动词 + 宾语，是全工程统一的套路。')

h2('4.5 软限位：宁可够不着，也别顶死')
para('uart_cmd.c 里给每个关节都设了上下限：')
code("""static const uint8_t ANG_MIN[5] = {0, 30, 40, 20, 40};
static const uint8_t ANG_MAX[5] = {0, 140, 120, 90, 140};
//                              座  肩   肘   爪   底
// 下标 0 不用，1=肩 2=肘 3=爪 4=底座""")
para('数组下标从 1 开始用，这样 g_ang[1] 就是 1 号关节，和 servo_set(1, ...) 的 id 完全对应，不用到处 -1。')
para('这些值还没标定，故意取得保守：物理行程可能是 20~160，我先限到 30~140，少走一点没关系，顶死烧舵机就麻烦了。')

h2('4.6 servo_sweep 为什么只扫 20°~160°')
code("""for (a = 20; a <= 160; a += 5)  { servo_set(id, a); HAL_Delay(25); }
for (a = 160; a >= 20; a -= 5)  { servo_set(id, (uint8_t)a); HAL_Delay(25); }""")
para('测试函数故意不走到 0 和 180——那是机械极限，很容易顶死。扫到 20~160 足以判断舵机是好的、方向对不对。')
tip('测试代码也要有安全意识。这是面试可以主动说的细节："我的自检函数避开了两个端点，因为没人想在调程序的时候烧舵机。"')

h2('4.7 一个可以主动讲的细节：TIM2 没开 CCR 预装载')
para('motor.c 的 CCMR 里设了 OCxPE（预装载），servo.c 里没设。区别是：')
table(['', '开预装载', '不开预装载'],
      [['CCR 何时生效', '下一个周期开始时', '立刻生效'],
       ['后果', '绝不会出现异常脉冲', '若在脉冲进行中改 CCR，可能出现一个偏长的脉冲'],
       ['本工程', 'motor.c 开了', 'servo.c 没开（单次脉冲偏长对舵机无影响）']])
para('为什么会这样？因为舵机是"每 20ms 检查一次脉宽"，偶尔一个脉冲变长 0.1ms，内部控制芯片会当成噪声滤掉，不会乱转。但如果以后要做连续调速的机械臂（比如轨迹插值每 20ms 改一次脉宽），建议也把 OCxPE 打开。')
tip('能说出"这里我没开预装载，因为单次脉冲偏长对舵机无影响，但连续更新时应该打开"——这就叫"知道自己在干什么"。')

# ================= 第五章 =================
doc.add_page_break()
h1('五、循迹：车怎么自己找黑线')
h2('5.1 探头原理：红外对管看黑白')
para('TCRT5000 是一个红外发射管 + 一个光敏接收管。红外光照到白纸会反射回来（接收管导通，输出低/高），照到黑线被吸收（不反射）。模块上有个电位器调灵敏度，输出数字量。')
para('本工程用 4 路，等距排在车前，中间两路间距 10mm 左右，赛道线宽 30mm：')
code("""         S1     S2  |  S3     S4
      ○──────○──────○──────○
      权重-3  权重-1 权重+1  权重+3
            (物理左)      (物理右)""")

h2('5.2 track_read：把 4 个引脚读成 1 个字节')
code("""uint8_t track_read(void)
{
    uint8_t s1 = (HAL_GPIO_ReadPin(GPIOA, TRACK_PIN_S1) == GPIO_PIN_SET) ? 1 : 0;
    ...  // s2 s3 s4 同理
    return (uint8_t)((s4 << 3) | (s3 << 2) | (s1 << 1) | s2);
}""")
para('为什么打包成一个字节？好处是：判断状态只要一次比较——raw == 0x0F 就是"四个全白"，raw == 0x09 就是"中间两个压线"，比写四个 if 清晰得多。')
h3('那个 TRACK_REVERSE 是什么')
para('实物装上去后发现：物理最左边的探头接的其实是 S4，顺序是 S4, S3, S1, S2。不拆线也能修——在软件里重排一次：')
code("""#define TRACK_REVERSE 1
#if TRACK_REVERSE
    return (uint8_t)((s4 << 3) | (s3 << 2) | (s1 << 1) | s2);  // 实测物理顺序
#else
    return (uint8_t)((s1 << 3) | (s2 << 2) | (s3 << 1) | s4);  // 按接线表顺序
#endif""")
tip('这类"软件适配硬件"的开关值得讲：接线错误不必改硬件，加个宏切换就行，两边都保留，换车也不怕。')

h2('5.3 track_error：加权平均求偏差')
code("""static const int8_t w[4] = { -3, -1, +1, +3 };

for (i = 0; i < 4; i++)
{
    if (((v >> (3 - i)) & 0x01) == TRACK_ACTIVE)   // 压线的探头才参与
    {
        sum += w[i];  cnt++;
    }
}
if (cnt == 0) return 0;      // 一个都没压到：当直行处理
return (int8_t)(sum / cnt);  // 平均""")
para('算几个例子就懂了：')
table(['压线情况', '参与计算的权重', '结果 e', '含义'],
      [['只有 S2、S3 压线', '-1, +1', '0', '线在正中间，直行'],
       ['只有 S3 压线', '+1', '+1', '线略偏右，右转一点'],
       ['只有 S4 压线', '+3', '+3', '线很偏右，右转多一点'],
       ['S1、S4 都压线', '-3, +3', '0', '十字路口（两端同时压线）'],
       ['全白', '无', '0', '丢线（交给上层处理）']])
para('为什么要除以 cnt？因为压线的探头数量不固定。如果直接求和，压 1 个探头和压 2 个探头的幅度差一倍，控制会抖。除以数量就是"这些压线探头的平均位置"，量纲稳定。')
para('为什么权重是 -3、-1、+1、+3？因为这样误差范围正好是 ±3，再乘 TRACK_W_K=8 得到 ±24 的转向量——留了足够余量给 TRACK_W_MAX=45 限幅，也保证满舵时能拐过来。')

h2('5.4 控制律：这就是一个 P 控制器')
code("""w = -(int)e * TRACK_W_K;      // e: 偏差（探头看到的位置）
if (w >  TRACK_W_MAX) w =  TRACK_W_MAX;
if (w < -TRACK_W_MAX) w = -TRACK_W_MAX;
mecanum(spd, 0, w);""")
para('P = 比例（Proportional）。误差越大，修正越猛，误差为零就不修正。这就是最经典的 PID 里的 P 项，只不过这里省掉了 I 和 D。')
table(['项', '作用', '本工程'],
      [['P 比例', '按当前误差大小修正', '用了：w = e × 8'],
       ['I 积分', '消除稳态误差（比如车总是差一点点才回正）', '没用'],
       ['D 微分', '预测误差变化趋势，抑制过冲', '没用']])
para('为什么不用 I 和 D？因为循迹是"盯着当前线在哪"的位置控制，超调本来就不大；加 I 容易积分饱和导致画龙，加 D 又会被探头噪声放大。先用 P 跑通，是工程上正确的顺序。')
tip('面试被问"你用了 PID 吗"——诚实答："循迹用了纯 P 控制，误差乘系数得到转向量；电机开环没有编码器，所以没有速度闭环。PID 我只理解原理，实际调参经验还在积累。"这种回答比硬说"用了 PID"安全得多，因为一追问参数就露馅。')

h2('5.5 弯道自动降速')
code("""int spd = TRACK_SPEED;
if      (ae >= 3) spd = TRACK_SPEED * 70 / 100;
else if (ae == 2) spd = TRACK_SPEED * 80 / 100;
else if (ae == 1) spd = TRACK_SPEED * 90 / 100;
mecanum(spd, 0, w);""")
para('偏差越大说明跟线越吃力，就减速，给转向更多时间。这是"速度-转角"耦合的简化版：直道 70%，最急的弯降到 49%。')
warn('这里是整数除法：70 * 70 / 100 = 49，不是 49.0。C 语言整数除法直接截断，不要写成 70/100*70（那会先算出 0）。这个坑被问过。')

h2('5.6 丢线处理：三种状态')
table(['raw 值', '含义', '处理'],
      [['0x0F', '四路全白 → 线丢了', '记住时刻 → 超过 800ms 就停车退出循迹；没超时则半速朝最后看到的方向扫'],
       ['0x09', '中间两路压线（1001）', '权重正好抵消 e=0，无法分辨方向，按上一次偏差的方向微转'],
       ['其它', '正常压线', '算 e → 算 w → 弯道降速 → 输出']])
code("""if (raw == 0x0F)                       // 全白：丢线
{
    if (g_lost_tick == 0) g_lost_tick = HAL_GetTick();   // 记录开始丢线的时刻

    if (HAL_GetTick() - g_lost_tick > TRACK_LOST_TIMEOUT)  // 找太久了
    {
        g_track_auto = 0; stop_all();                     // 停车并退出循迹
        return;
    }
    w = -(int)g_last_e_dir * TRACK_LOST_SWEEP;            // 朝最后的方向扫
    mecanum(TRACK_SPEED / 2, 0, w);                       // 半速
    return;
}
g_lost_tick = 0;                       // 看到线了，计时清零""")
para('这里有个状态变量设计值得讲：g_lost_tick == 0 表示"当前没丢线"，用作标记。因为 HAL_GetTick() 一上电就是非 0 的（从 0 开始涨），所以用 0 当"没丢线"是安全的。')

h2('5.7 为什么会有 0x09 这个特例')
para('当车压上一个急弯，线宽 30mm 会让中间两个探头同时压线。这时权重 -1 和 +1 相加正好是 0，e 算出来是 0——车会以为在正中间，直着冲出去。')
para('对策：记住上一次明显有偏的时刻（g_last_err），用它的方向继续微转：')
code("""if (raw == 0x09)
{
    if (g_last_err >= 2)       e = 1;
    else if (g_last_err <= -2) e = -1;
    else                       e = 0;    // 之前就很正，直行
}""")
tip('这就是"传感器信息不足时，用历史状态推一个合理动作"。控制里叫状态机或迟滞，面试讲这个例子比空谈 PID 有说服力得多。')

h2('5.8 这套方案的天花板（主动交代比被问出来好）')
bullet('四路探头只能给出 ±3 的位置量化，分辨率有限，过急弯会丢线。', '局限一：')
bullet('开环驱动：PWM 占空比不等于实际转速，电池电压下降、地面摩擦变化都会让速度变，所以同样的参数在不同电量下表现不同。', '局限二：')
bullet('没有编码器就没有里程，做不了"走 1 米停"这类动作。', '局限三：')
para('改进方向（说出来加分）：加编码器做速度闭环 + 用八路探头提高分辨率 + 用陀螺仪（MPU6050）做转向角闭环。')

# ================= 第六章 =================
doc.add_page_break()
h1('六、串口与蓝牙：命令怎么进来')
h2('6.1 USART1 配置')
code("""huart1.Instance          = USART1;
huart1.Init.BaudRate     = 9600;
huart1.Init.WordLength   = UART_WORDLENGTH_8B;
huart1.Init.StopBits     = UART_STOPBITS_1;
huart1.Init.Parity       = UART_PARITY_NONE;
huart1.Init.Mode         = UART_MODE_TX_RX;
huart1.Init.HwFlowCtl    = UART_HWCONTROL_NONE;
huart1.Init.OverSampling = UART_OVERSAMPLING_16;
HAL_UART_Init(&huart1);""")
para('9600-8-N-1 是最常见的配置：每秒 9600 个位，8 位数据，无校验，1 位停止位。蓝牙模块（HC-05/06）默认就是这个，直接对上。')

h2('6.2 三种接收方式对比（高频面试题）')
table(['方式', '怎么工作', '优点', '缺点', '本工程'],
      [['轮询 Polling', '主循环反复问"收到没有"', '最简单，不占中断', '问的间隙来的字节会丢', '← 用的这个'],
       ['中断 IT', '每收 1 字节进一次中断', '不丢字节，实时', '要写回调、要环形缓冲', '曾实现过'],
       ['DMA', '硬件自动搬进内存', 'CPU 几乎不参与，适合大批量', '配置复杂，小数据没必要', '没用']])
para('关于"轮询会丢字节"要能讲清楚具体丢在哪：')
code("""主循环一圈的时间 = 执行 uart_cmd_poll() 的全部时间
如果这一圈里刚好来了 2 个字节：
  第 1 个字节被读走，
  第 2 个字节一直等在硬件寄存器里，
  但硬件寄存器只有 1 个字节的空间 → 第 3 个字节一来就把它覆盖（溢出 ORE）
所以连续快速按键时，指令可能丢。""")
para('本工程为什么还敢用轮询？因为主循环很快（几微秒一圈），而且手机 App 的按键是人手点的间隔，远大于一圈的时间。实测没丢过。')

h2('6.3 uart_cmd_poll：一个主循环里的"假操作系统"')
para('这是整个工程的调度中心。它把不同的事情按各自需要的频率轮流做：')
table(['任务', '频率', '实现方式'],
      [['收串口字节', '每圈一次', 'HAL_UART_Receive(..., 超时 0)'],
       ['机械臂按住连续动', '每 80ms', 'HAL_GetTick() 差值比较'],
       ['循迹监视打点', '每 200ms', '同上'],
       ['自动循迹控制', '每 10ms', '同上'],
       ['断连保护', '30s', '同上']])
code("""void uart_cmd_poll(void)
{
    /* 1) 收 1 个字节，超时 0 = 不阻塞 */
    if (HAL_UART_Receive(&huart1, &g_rx_byte, 1, 0) == HAL_OK)
        handle_byte(g_rx_byte);

    /* 1.5) 机械臂按住连续动 */
    if (g_ui_mode)
    {
        if (HAL_GetTick() - g_arm_last >= ARM_STEP_MS)
        { g_arm_last = HAL_GetTick(); arm_tick_advance(); }
    }
    else g_arm_last = HAL_GetTick();      // 不在机械臂模式就让计时器一直"贴住现在"

    /* 2) 循迹监视 */
    if (g_track_mon && (HAL_GetTick() - g_track_tick > 200)) { ... }

    /* 2.5) 自动循迹：每 10ms 一次 */
    if (g_track_auto) { ... return; }

    /* 3) 断连保护 */
    if (g_dir != DIR_STOP && (HAL_GetTick() - g_last_tick > CMD_TIMEOUT_MS))
    { g_dir = DIR_STOP; stop_all(); }
}""")
para('注意 else 分支那句 g_arm_last = HAL_GetTick()：它让"离开机械臂模式期间计时器一直贴着当前时间"，这样下次切回机械臂模式时不会因为欠了很长时间而立刻猛走好几步。')

h2('6.4 HAL_GetTick 的减法为什么要写成"先减后比"')
code("""if (HAL_GetTick() - g_last_tick > CMD_TIMEOUT_MS)   // 正确
if (HAL_GetTick() > g_last_tick + CMD_TIMEOUT_MS)   // 错误""")
para('因为 HAL_GetTick() 返回值是 uint32_t，49.7 天会回绕。相减得到的是"经过了多久"，即使回绕了差值依然正确（无符号减法天然处理回绕）。而先加后比在回绕点附近会瞬间判断错。')
tip('面试问"定时器溢出怎么办"，答"用无符号差值比较，不用绝对时间比较"就够了。')

h2('6.5 指令协议：为什么单字符就够')
para('手机 App 的按钮只能发字符串，所以协议设计成"一个字符一个动作"：')
table(['字符', '走位模式（默认）', '机械臂模式'],
      [['F/B', '前进 / 后退', '肩 上 / 下'],
       ['L/R', '左平移 / 右平移', '肘 伸 / 收'],
       ['Q/E', '原地左转 / 右转', '爪 开 / 合'],
       ['S', '停止（循迹时真停）', '松手，关节全停'],
       ['A/K', '自动循迹开关 / 循迹监视', '底座 左 / 右 20°'],
       ['U/T', '取块宏 / 报角度', '报角度 / 报角度'],
       ['Z', '全部回中', '全部回中'],
       ['D', '10° / 1° 精调切换', '同左'],
       ['# 或 *', '切换模式', '切换模式'],
       ['0', '单电机自检', '—'],
       ['1~9', '速度 10%~90%', '—']])
para('模式切换的设计动机值得讲：手机 App 的按钮页只有 11 个格子，装不下"6 个走位 + 8 个关节"共 14 个动作。所以让同一批按键在两种模式下代表不同含义，按 # 切换。这是"用有限 UI 表达更多功能"的典型做法——状态机模式。')

h2('6.6 handle_byte 的结构')
para('三层结构，从上到下依次判断：')
code("""void handle_byte(uint8_t c)
{
    1. 先回显（把收到的字符原样发回手机，方便确认板子收到了）
    2. 判断模式切换字符（# / *）→ 切完 return
    3. 如果是机械臂模式 → 走机械臂那一套 switch，然后 return
    4. 走位模式：
       a) 运动指令 F/B/L/R/Q/E/S
       b) 功能指令 K/0/V/W/X/Y/Z/T/D/A/U/C
       c) 数字 1~9 → 设速度
}""")
para('为什么"回显"要做？调试时手机 App 能看到板子到底收到没有。如果按了没反应，先看有没有回显——没有回显是通信问题，有回显但没动是逻辑问题。这是最有效的分诊方法。')

h2('6.7 append_int：为什么不用 sprintf')
code("""static uint8_t *append_int(uint8_t *p, int v)
{
    char tmp[4];
    int  n = 0;
    if (v < 0) { *p++ = '-'; v = -v; }
    if (v == 0) tmp[n++] = '0';
    while (v > 0) { tmp[n++] = (char)('0' + v % 10); v /= 10; }
    while (n > 0) *p++ = tmp[--n];       // 倒序写回
    return p;                             // 返回"写完了，下一个字从这开始"
}""")
para('三个理由：')
bullet('sprintf 会把整个格式化库链进来，Flash 多占几 KB，栈多占几百字节，在 64KB/20KB 的 F103C8 上很奢侈。', '① 体积：')
bullet('sprintf 内部有除法、有状态机，一次几十微秒；这里只处理 0~180 的小整数，10 行更快。', '② 速度：')
bullet('返回新指针，可以链式拼接："J:S" + 90 + " E90..."，不用先算每段多长。', '③ 好用：')
para('具体用法：')
code("""*p++ = 'S'; p = append_int(p, g_ang[1]);
*p++ = ' '; *p++ = 'E'; p = append_int(p, g_ang[2]);
...
HAL_UART_Transmit(&huart1, buf, (uint16_t)(p - buf), 20);  // 长度用指针差算""")
tip('最后那行 (p - buf) 是"指针相减":两个同一数组内的指针相减，结果是元素个数。这样就不用维护一个 len 变量，少一个出错的地方。')

h2('6.8 断连保护')
code("""if (g_dir != DIR_STOP &&
    (HAL_GetTick() - g_last_tick > CMD_TIMEOUT_MS))
{
    g_dir = DIR_STOP;  stop_all();
}""")
para('手机掉线或蓝牙断开时，车不会一直跑。这里设成 30 秒而不是更短，是因为调试时经常要停手想几秒，太短会误停。')
warn('循迹模式下这个保护不生效——因为循迹是"自动开"，不需要手机发指令。所以循迹分支里有自己的丢线停车逻辑。')

# ================= 第七章 =================
doc.add_page_break()
h1('七、机械臂控制（含一次真实的烧舵机事故复盘）')
h2('7.1 角度状态机')
code("""static uint8_t g_ang[5] = {0, 90, 90, 90, 90};   // 0 号不用，1~4 = 肩肘爪底
static const uint8_t ANG_MIN[5] = {0, 30, 40, 20, 40};
static const uint8_t ANG_MAX[5] = {0, 140, 120, 90, 140};""")
para('为什么要维护 g_ang 而不是直接读舵机？因为舵机没法告诉你它在哪——它只有输入没有输出。所以软件必须自己记着"我让它转到多少度了"。')
warn('这意味着：如果舵机被外力掰动过，g_ang 就和实际位置不一致了。这叫"开环系统无法感知真实状态"。解决办法是通电回中时（servo_center_all）把 g_ang 全部重置成 90，让软件和硬件重新对齐。')

h2('7.2 "按住连续动"和那个把自己舵机烧掉的 bug')
para('需求：手指按住按钮，关节持续转；松手，停。')
para('第一版实现（错的）：')
code("""if (++g_arm_tick >= 3)     // ← 数"主循环跑了几圈"
{
    g_arm_tick = 0;
    joint_move_n(id, dir, 3);
}""")
para('为什么错得这么彻底？主循环一圈只要几微秒。按了一圈 5us 算，3 圈 = 15us，一秒钟能触发 6 万多次，每次走 3°——等于手指按下去的瞬间，关节就以"时间上无限快"的速度冲向限位，然后一直顶死，嗡嗡响、发烫，烧了。')
para('正确实现（现在）：')
code("""#define ARM_STEP_MS      80    // 每 80ms 走一步
#define ARM_STEP_COARSE   2    // 粗调 2°/步  ≈ 25°/s
#define ARM_STEP_FINE     1    // 精调 1°/步  ≈ 12.5°/s

static void arm_hold(uint8_t id, int8_t dir)
{
    /* 按下立刻走一步：手感"一按就动"，短按也有反应。
       只在方向变化时走，避免 App 连发同一字母时步子越走越快。 */
    if (dir && g_arm_dir[id] != dir)
    {
        joint_move_n(id, dir, g_fine ? ARM_STEP_FINE : ARM_STEP_COARSE);
        g_arm_last = HAL_GetTick();
    }
    g_arm_dir[id] = dir;    // 记住方向，靠主循环定时推进
}""")
para('主循环里每 80ms 推进一次：')
code("""if (HAL_GetTick() - g_arm_last >= ARM_STEP_MS)
{
    g_arm_last = HAL_GetTick();
    arm_tick_advance();      // 四个关节里谁有方向就走谁
}""")
tip('这个 bug 的教训可以总结成一句话：任何"按时间发生"的事情，计时源必须是真实时间（HAL_GetTick），不能数 CPU 循环次数——CPU 有多快，只有时钟知道。')

h2('7.3 一个让我调了三轮的问题：还是太快')
para('改成 80ms 后仍然觉得快。原因不在步进间隔，而在换算：')
table(['版本', '步长', '间隔', '角速度', '手感'],
      [['v1（错）', '3°', '数循环（≈15us）', '≈无穷快', '直接顶死烧毁'],
       ['v2', '3°', '30ms', '100°/s', '太快，手跟不上'],
       ['v3', '2°', '50ms', '40°/s', '还是快'],
       ['v4（现在）', '2°', '80ms', '25°/s', '能精确控制'],
       ['v4 精调', '1°', '80ms', '12.5°/s', '标定用']])
para('角速度 = 步长 ÷ 间隔。想调手感只改这两个数，公式写在代码注释里，下次不用重新推。')

h2('7.4 ramp_all：四个关节同时到位')
para('半自动姿态需要"肩、肘、爪、底座一起动，同时到达"，而不是一个动完再动一个。算法是：')
code("""1. 算出每个关节要走多少度 n[i]，找出最大步数 nmax
2. 每拍（共 nmax 拍）里，每个关节走：cur + 方向 × s × n[i] / nmax
   → 走得远的关节每拍走多格，走得近的走少格，大家一起在第 nmax 拍到达
3. 每拍之间 HAL_Delay(总时长 / nmax)""")
para('这就是"比例插值"：把每个关节的行程按同一个百分比推进，天然同步。')
warn('ramp_all 是阻塞的（内部有 HAL_Delay），一次 3~4 秒。所以调用前必须先停车、退出循迹，否则车会带着伸出去的机械臂继续跑。代码里 pose_take/pose_drop 开头就是这三行：g_track_auto = 0; g_dir = DIR_STOP; stop_all();')

h2('7.5 现在为什么不用半自动')
para('机械臂的舵机位置还没标定准（夹不夹得住、够不够得着都靠试），半自动姿态的角度全是占位值。所以面试时实话实说：')
tip('"机械臂的力矩和行程还在标定，目前用手动模式逐个关节操作，半自动姿态的代码框架已经写好（ramp_all 做比例插值），等角度标定完就能直接用。"')

# ================= 第八章 =================
doc.add_page_break()
h1('八、命名规则：一看名字就知道干什么')
h2('8.1 我自己的三条命名规矩')
table(['规矩', '例子', '为什么'],
      [['模块名做前缀', 'motor_set / servo_set / track_read', '一眼知道属于哪个文件，搜索方便'],
       ['动词 + 宾语', 'motor_center_all / arm_release_all', '念出来就是一句英文祈使句'],
       ['内部函数加 static', 'pwm_write / append_int / apply', '告诉编译器"别暴露给别人"，也告诉读者"这是我的零件"']])
para('反例（这类名字要避免）：')
table(['坏名字', '问题', '改法'],
      [['doit() / func1()', '完全不知道干什么', 'motor_selftest()'],
       ['MotorSetSpeed()', '大小写混用，风格不统一', 'motor_set()'],
       ['get_data()', '哪个模块的什么数据？', 'track_read()']])

h2('8.2 全工程自定义函数表（面试被问"你写了哪些函数"直接背这张表）')
table(['函数', '所在文件', '作用', '命名拆解'],
      [['motor_init', 'motor.c', '初始化 TIM3 四路 PWM + 8 个方向脚', 'motor + init'],
       ['motor_set', 'motor.c', '设置一个电机的方向和速度', 'motor + set'],
       ['motor_all_stop', 'motor.c', '四个电机全部滑行停止', 'motor + all + stop'],
       ['pwm_write', 'motor.c', '把 0~100 写进对应 CCR（static）', 'pwm + write'],
       ['servo_init', 'servo.c', '初始化 TIM2 四路 50Hz PWM，全部回中', 'servo + init'],
       ['servo_set', 'servo.c', '设置一个舵机角度 0~180', 'servo + set'],
       ['servo_center_all', 'servo.c', '四个舵机回 90°', 'servo + center + all'],
       ['servo_sweep', 'servo.c', '测试用：在 20~160 之间往返', 'servo + sweep（扫）'],
       ['angle_to_ccr', 'servo.c', '角度→脉宽计数值换算（static）', 'angle + to + ccr'],
       ['track_init', 'track.c', '4 个循迹脚配上拉输入', 'track + init'],
       ['track_read', 'track.c', '读 4 路，打包成 1 字节', 'track + read'],
       ['track_error', 'track.c', '加权平均算偏差 -3~+3', 'track + error'],
       ['uart_cmd_init', 'uart_cmd.c', '初始化三个子模块 + 停车', 'uart_cmd + init'],
       ['uart_cmd_poll', 'uart_cmd.c', '主循环调度中心', 'uart_cmd + poll（轮询）'],
       ['handle_byte', 'uart_cmd.c', '处理一个收到的字符（static）', 'handle + byte'],
       ['apply', 'uart_cmd.c', '按当前方向+速度输出到电机（static）', 'apply = 生效'],
       ['stop_all', 'uart_cmd.c', '停车 + 灭灯（static）', 'stop + all'],
       ['mecanum', 'uart_cmd.c', '三自由度解算成四轮速度（static）', 'mecanum（麦轮）'],
       ['joint_move_n', 'uart_cmd.c', '关节走 n 度，带软限位（static）', 'joint + move + n'],
       ['joint_move', 'uart_cmd.c', '关节走一步（按粗调/精调）（static）', 'joint + move'],
       ['joint_step', 'uart_cmd.c', '走一步并回报角度（static）', 'joint + step'],
       ['arm_hold', 'uart_cmd.c', '按住：记录方向（static）', 'arm + hold'],
       ['arm_release_all', 'uart_cmd.c', '松手：清掉所有方向（static）', 'arm + release + all'],
       ['arm_tick_advance', 'uart_cmd.c', '定时推进一步（static）', 'arm + tick + advance'],
       ['ramp_all', 'uart_cmd.c', '多关节比例插值到目标姿态（static）', 'ramp + all'],
       ['pose_take / pose_drop', 'uart_cmd.c', '取块/放块宏动作（static）', 'pose + 动作'],
       ['track_report', 'uart_cmd.c', '回一行循迹状态 T:xxxx（static）', 'track + report'],
       ['report_joints', 'uart_cmd.c', '回一行关节角度 J:...（static）', 'report + joints'],
       ['append_int', 'uart_cmd.c', '整数转字符串追到缓冲（static）', 'append + int'],
       ['motor_selftest', 'uart_cmd.c', 'M1~M4 轮流转 1 秒（static）', 'motor + selftest'],
       ['SystemClock_Config', 'main.c', '时钟配置（CubeMX 生成）', 'SystemClock + Config'],
       ['MX_GPIO_Init', 'main.c', 'GPIO 初始化（CubeMX 生成）', 'MX_ = CubeMX 生成标记']])

h2('8.3 HAL 函数的命名规则（学会拆词，就不会再"不知道它干什么"）')
code("""HAL_UART_RxCpltCallback
 │    │    │   │     └── Callback：回调（不是主动调，是"被叫"）
 │    │    │   └──────── Cplt：Complete，完成
 │    │    └──────────── Rx：Receive，接收
 │    └───────────────── UART：外设名
 └────────────────────── HAL：库名""")
table(['词', '意思', '例子'],
      [['Init / DeInit', '初始化 / 反初始化', 'HAL_UART_Init'],
       ['Tx / Rx', '发送 / 接收', 'HAL_UART_Transmit / Receive'],
       ['IT / DMA 后缀', '中断方式 / DMA 方式', 'HAL_UART_Receive_IT'],
       ['Cplt / Half', '完成 / 一半（DMA）', 'HAL_UART_RxCpltCallback'],
       ['Error / Abort', '出错 / 中止', 'HAL_UART_ErrorCallback'],
       ['Msp', 'MCU Support Package，底层资源', 'HAL_UART_MspInit'],
       ['Ex 后缀', '扩展版本', 'HAL_UARTEx_ReceiveToIdle'],
       ['__HAL_ 双下划线', '宏，不是函数（直接操作寄存器）', '__HAL_RCC_GPIOA_CLK_ENABLE()']])

h2('8.4 怎么查一个陌生的 HAL 函数（四步法）')
para('头文件里只有声明没有说明——说明在 .c 文件里。以 HAL_UART_RxCpltCallback 为例：')
code("""第一步：去头文件看名字，猜个大概
        Drivers/STM32F1xx_HAL_Driver/Inc/stm32f1xx_hal_uart.h

第二步：去同名 .c 文件搜这个名字，读定义上方的注释
        Drivers/STM32F1xx_HAL_Driver/Src/stm32f1xx_hal_uart.c
        /**
         * @brief  Rx Transfer completed callbacks.
         * @param  huart  Pointer to a UART_HandleTypeDef structure
         * @retval None
         */
        __weak void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) { }

第三步：翻 .c 文件最前面 300 行，那里是整份"使用说明书"
        *** Interrupt mode IO operation ***
        (+) Receive an amount of data using HAL_UART_Receive_IT()
        (+) At reception end of transfer HAL_UART_RxCpltCallback
            is executed and user can add his own code

第四步：最后兜底——看谁调用它
        HAL_UART_IRQHandler 里调用 HAL_UART_RxCpltCallback(huart);
        → 立刻知道这是中断里触发的""")
para('关于 __weak：库里的定义前面带 __weak，意思是"弱符号"。你自己写一个同名的强符号，链接时你的版本会把库里的覆盖掉。所以 HAL_UART_RxCpltCallback 不需要在头文件里声明，只要你在自己的 .c 里写对名字，它就是你的了。')
warn('拼错名字 = 静默失败。HAL 不会报错，因为库里的弱定义还在，程序照常编译通过，只是你的代码永远不会被调用。这是新手最容易卡住的地方——代码没报错，但就是不执行。')

# ================= 第九章 =================
doc.add_page_break()
h1('九、面试问答：20 个高频问题')
para('每题给"标准答法"，都是本工程真实情况。答的时候先说结论，再补细节，不要一上来就讲原理。')

qa('简单介绍一下你的项目。',
   ['这是一台 STM32F103C8T6 的四轮麦克纳姆轮小车，上面装了一个 4 自由度机械臂。',
    '主控负责三件事：接收手机蓝牙发来的单字符指令、驱动四个电机做全向移动、读四路循迹探头做自动巡线；另外给四个舵机输出 50Hz PWM 摆机械臂。',
    '软件上是裸机单循环结构，没有 RTOS，用 HAL_GetTick 的毫秒时间戳把不同任务切成时间片轮流执行。',
    '代码按模块分成 motor / servo / track / uart_cmd 四个自己写的模块，硬件初始化交给 CubeMX 生成的代码。'])

qa('PWM 的频率和占空比是怎么算的？',
   ['两个公式：计数频率 = 72MHz / (PSC+1)，PWM 频率 = 计数频率 / (ARR+1)，占空比 = CCR / (ARR+1)。',
    '电机用的 TIM3，PSC=71、ARR=99，得到 1MHz 计数、10kHz PWM，CCR 的数值正好等于占空比的百分数。',
    '舵机用的 TIM2，同样 1MHz 计数，ARR=19999 得到 50Hz 即 20ms 周期，CCR 的数值正好等于脉宽的微秒数。',
    '两个定时器都用了 PSC=71 来把 72MHz 降到 1MHz，这样 CCR 的物理含义很直观。'])

qa('为什么 APB1 是 36MHz，TIM3 却按 72MHz 算？',
   ['STM32 的定时器时钟有一个自动倍频：当 APB 预分频系数不等于 1 时，定时器时钟 = 总线时钟 × 2。',
    '我的 APB1 分频是 2，所以 PCLK1 = 36MHz，TIM3 实际拿到 36 × 2 = 72MHz。',
    'APB2 分频是 1，所以 USART1 直接是 72MHz，不倍频。'])

qa('中断优先级是怎么分配的？',
   ['F103 只有 4 位优先级，我用的默认分组 4，也就是 4 位全给抢占优先级，范围 0~15，数字越小越高。',
    '工程目前只有一个中断：USART1，设在 0，最高级，因为串口接收要求实时，怕丢字节。',
    '如果以后加编码器，我会把编码器放最高，因为漏脉冲不可恢复；串口次之；控制周期定时器再低一点；SysTick 放最低，它只负责数毫秒。',
    '原则是：怕丢数据的排高，怕周期抖的排高，能轮询的就不进中断。'])

qa('串口收了数据怎么处理？',
   ['目前是轮询：主循环每圈调一次 HAL_UART_Receive，超时时间设成 0 表示只查询不等待。',
    '收到一个字节就交给 handle_byte 解析，单字符协议，一个字符一个动作。',
    '我也实现过中断加环形缓冲的版本：每收一个字节进 USART1_IRQHandler，回调里只做两件事——存进 64 字节环形缓冲、重新调用 HAL_UART_Receive_IT 武装接收。',
    '但考虑到主循环很快、人手按键间隔远大于一圈时间，实测轮询不丢数据，为了减少变量就先用轮询。'])

qa('为什么要用环形缓冲？',
   ['中断来一个字节就存一个，主循环有空再取，两边速度解耦。',
    'head 只在中断里改，tail 只在主循环里改，单生产者单消费者，不需要关中断加锁。',
    '空一个位置来区分"满"和"空"；两个变量都要 volatile，否则编译器可能把它们优化到寄存器里，中断改了主循环看不到。'])

qa('麦克纳姆轮是怎么实现全向移动的？',
   ['每个轮子带 45 度小辊，所以轮子的推力方向是斜的，四个轮子配合就能合成前后、左右、旋转三个自由度的运动。',
    '四轮速度公式：M1 = vx+vy-w，M2 = vx-vy+w，M3 = vx-vy-w，M4 = vx+vy+w。',
    '前进时四个都给 vx；横移时两侧符号相反；旋转时左侧反向、右侧同向。',
    '我实际装车后发现左右两侧镜像了，所以把 vy 和 w 一起取负做整体镜像，前进后退不受影响。'])

qa('如果四个轮子的目标速度都超过限幅怎么办？',
   ['不能各自砍到 80，那样四个轮子的比例就变了，车会走歪。',
    '正确做法是找出绝对值最大的那个，然后四个一起等比缩小到 80。',
    '比如 25/115/25/115 会变成 17/80/17/80，比例保持，方向不变，只是整体慢一点。',
    '这在控制里叫饱和处理，要点是保比例不保绝对值。'])

qa('舵机是怎么控制角度的？',
   ['舵机只需要一个 50Hz 的 PWM，脉宽决定角度。',
    'SG90 和 MG90S 的标准是 1ms 对应 0 度、2ms 对应 180 度，中间的 1.5ms 是 90 度。',
    '我的 TIM2 配成 1MHz 计数、ARR=19999，所以 CCR 直接写微秒数就行，换算公式是 1000 + angle*1000/180。',
    '一开始我照抄了 0.5 到 2.5ms 的方案，结果舵机顶到内部限位堵转，烧掉了一个肘部舵机，后来改回标准范围就好了。'])

qa('舵机嗡嗡响发烫是什么原因？',
   ['堵转。舵机想转到的位置超出了机械行程，电机一直用力但转不动，电流全变成热。',
    '常见原因有三个：脉宽范围给太宽、软件限位没写、机械结构卡住。',
    '我的处理是三层保护：脉宽只用 1 到 2ms 的标准范围、每个关节在软件里设 ANG_MIN 和 ANG_MAX、自检函数只扫 20 到 160 度避开两个端点。'])

qa('循迹的原理是什么？',
   ['四路红外探头，压黑线输出一种电平，压白底输出另一种。',
    '我给四个探头加了权重 -3、-1、+1、+3，把压线的探头权重求平均，得到当前位置偏差，范围正负 3。',
    '偏差乘以系数 8 得到转向量，限幅在正负 45，然后和基础速度一起送进麦轮解算。',
    '本质上是位置环的 P 控制：偏差大就转得多，偏差为零就直行。'])

qa('为什么除以压线探头的数量？',
   ['因为压线的探头数量不固定，压一路和压两路的权重和差别很大。',
    '除以数量得到的是"压线位置的平均值"，量纲稳定，不会因为多压一路就突然加大转向。',
    '这也让十字路口这种两端同时压线的情况，权重相互抵消，结果正好是 0，当作直行处理。'])

qa('线丢了怎么办？',
   ['分两种情况。全白，说明四个探头都没压到线。',
    '我记录了最后一次看到线的方向，丢线时朝那个方向半速扫，同时记下丢线时刻。',
    '如果超过 800ms 还找不到，就停车并退出循迹，避免车一直转圈。',
    '另一种是中间两路同时压线，权重正好抵消也算不出方向，这时我按上一次明显偏差的方向继续微转，等外侧探头压上线再接管。'])

qa('你的循迹速度能再快吗？',
   ['能，但要看弯道。直道可以给到 80% 的上限，我现在的 70% 是为了过弯稳。',
    '我已经做了弯道自动降速：偏差越大速度越低，最急的弯降到 49%。',
    '再要快就得换方案：探头增到八路提高分辨率，或者加陀螺仪做转向角闭环。',
    '单靠四路探头的量化精度，速度再提就会在急弯冲线。'])

qa('用了 PID 吗？',
   ['循迹是纯 P 控制，误差乘系数得到转向量。',
    '电机是开环的，没有编码器，所以没有速度闭环，这也是我的局限：同样的 PWM 在不同电量和不同地面下实际速度不一样。',
    '下一步计划是加编码器做速度 PI 闭环，这样直线更稳、速度也更可控。'])

qa('主循环一圈要执行很多任务，会不会互相卡住？',
   ['我用的是时间片轮询：每个任务都有自己的时间戳，用 HAL_GetTick 的差值和自己的周期比较，到点了才执行。',
    '比如循迹 10ms 一次，机械臂步进 80ms 一次，循迹打点 200ms 一次。',
    '关键是不能用 HAL_Delay 干等，那样会把其他任务全停住。工程里唯一允许阻塞的是半自动姿态宏，所以它一开始就停车退出循迹。'])

qa('为什么时间比较要写成 now - last > period，不能写 now > last + period？',
   ['HAL_GetTick 返回 uint32，大约 49.7 天回绕一次。',
    '无符号数相减得到的是"经过了多久"，即使回绕了差值依然正确。',
    '而先加后比在回绕点附近会突然判断错误。'])

qa('CubeMX 生成的代码能改吗？重新生成会不会丢？',
   ['能改，但只能改 USER CODE BEGIN 和 END 之间的部分，那部分重新生成会保留。',
    '区外的代码会被覆盖，比如引脚初始化、NVIC 配置都在区外，要改就得回 CubeMX 的 .ioc 里改。',
    '我自己的模块文件 motor.c、servo.c、track.c、uart_cmd.c 完全不受 CubeMX 影响，因为它们是独立的文件。'])

qa('这个项目如果重做，你会改什么？',
   ['第一是加编码器，做速度闭环，现在开环最大的问题是速度不稳定。',
    '第二是把电机驱动从 L298N 换成 TB6612 或者 DRV8871，L298N 压降大、发热严重。',
    '第三是循迹探头从四路加到八路，提高位置分辨率。',
    '第四是机械臂做角度标定，把半自动姿态真正跑起来。'])

# ================= 第十章 =================
doc.add_page_break()
h1('十、三分钟讲工程的完整口述稿')
para('面试时如果对方说"你讲讲你的项目"，就照这个顺序讲，控制在三分钟内：')
code("""【30 秒：是什么】
这是一台 STM32F103C8T6 的麦克纳姆轮小车，带 4 自由度机械臂。
主要功能：手机蓝牙遥控全向移动、四路红外自动巡线、四个舵机控制机械臂取放物块。

【60 秒：硬件和软件架构】
硬件上，TIM3 输出四路 10kHz PWM 驱动两个 L298N，八个方向脚控制正反转。
TIM2 输出四路 50Hz PWM 给舵机，脉宽 1 到 2 毫秒对应 0 到 180 度。
USART1 接蓝牙，9600 波特率，单字符协议。
PA4、PA5、PA8、PA11 接四路循迹探头。

软件上分两层：CubeMX 生成的部分管时钟、引脚、串口初始化；
我自己写了四个模块——motor 管电机和麦轮解算，servo 管舵机，
track 管探头读取和偏差计算，uart_cmd 管指令解析和主循环调度。
全部是裸机单循环，用 HAL_GetTick 做时间片轮询。

【60 秒：三个技术点】
第一个是麦轮解算。四个轮子的速度由 vx、vy、w 三个量线性组合，
我做了等比限幅，四轮一起缩比例，保证超速时方向不变。

第二个是循迹。四路探头加权平均得到正负 3 的偏差，
乘系数 8 得到转向量，做了限幅和弯道降速，
丢线时朝最后的方向半速扫，800ms 找不到就停车。

第三个是舵机安全。我烧过一个舵机，原因是脉宽范围给太宽、
顶到机械限位堵转。后来改成标准 1 到 2 毫秒，加了三层保护：
软件限位、保守的自检范围、按键操作的速度限制。

【30 秒：不足和计划】
最大的不足是电机开环、没有编码器，速度不稳。
下一步计划加编码器做速度闭环，探头加到八路提高分辨率，
机械臂做角度标定把半自动动作跑起来。""")
tip('面试官最想听的是"你踩过什么坑、怎么解决的"。烧舵机那段和"数循环次数当计时"那个 bug 是全篇最真实的部分，一定要讲。')

# ================= 附录 A =================
doc.add_page_break()
h1('附录 A：速查卡')
h2('A.1 公式')
code("""计数频率 f_CNT = 定时器时钟 / (PSC + 1)
PWM 频率   f_PWM = f_CNT / (ARR + 1)
占空比     duty  = CCR / (ARR + 1)
脉宽(us)   = CCR × (PSC + 1) / 定时器时钟(MHz)
舵机角度   CCR = 1000 + angle × 1000 / 180     (1us 计数)
角速度     = 步长(度) / 周期(s)""")
h2('A.2 引脚速查')
code("""舵机 TIM2:  PA0=肩  PA1=肘  PA2=爪  PA3=底座
电机 TIM3:  PA6=M1  PA7=M2  PB0=M3  PB1=M4
循迹:       PA4=S1  PA5=S2  PA8=S3  PA11=S4
串口:       PA9=TX  PA10=RX
方向:       PB5/6=M1  PB7/8=M2  PB9/10=M3  PB11/12=M4
LED:        PC13（低电平亮）""")
h2('A.3 关键参数')
table(['参数', '值'],
      [['主频', '72 MHz'],
       ['TIM3', 'PSC=71, ARR=99 → 10 kHz'],
       ['TIM2', 'PSC=71, ARR=19999 → 50 Hz'],
       ['舵机脉宽', '1000~2000 us'],
       ['最大速度', '80%'],
       ['循迹速度', '70%（弯道 49%~63%）'],
       ['转向增益 K', '8'],
       ['转向限幅', '45%'],
       ['丢线超时', '800 ms'],
       ['循迹周期', '10 ms'],
       ['机械臂步进', '80 ms / 2°'],
       ['串口', '9600-8-N-1']])

h1('附录 B：故障现象 → 原因 → 排查顺序')
table(['现象', '最可能的原因', '先查什么'],
      [['程序下载了，灯不亮', 'GPIO 时钟没开 / PC13 极性搞反', '看 __HAL_RCC_GPIOC_CLK_ENABLE 有没有'],
       ['电机一直全速转，PWM 无效', 'L298N 跳线帽没拔', '拔掉 ENA/ENB 跳线帽'],
       ['电机不转但发烫', '没共地 / 方向脚接错', '万用表量单片机 GND 和驱动 GND 是否通'],
       ['车往前直走但左右平移反了', '左右电机镜像', '把 mecanum 里 vy、w 取负'],
       ['舵机嗡嗡响发烫', '脉宽超范围 / 顶到机械限位', '先确认 1~2ms，再看 ANG_MIN/ANG_MAX'],
       ['舵机不动', 'TIM2 通道没使能 / CCR 写错通道', '用 servo_sweep 单独测每个'],
       ['串口没回显', 'TX/RX 接反 / 波特率不对', '对调 TX RX，确认 9600'],
       ['有回显但车不动', '模式不对（在机械臂模式）/ 速度是 0', '发 # 切回走位模式'],
       ['循迹压线却不动', 'A 键没开 / 已因丢线超时退出', '按 A 重开，看有没有 A:TRACK-ON 回显'],
       ['循迹总在弯道冲出', '速度太快 / K 太小', '降 TRACK_SPEED，或加大 TRACK_W_K']])

doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_zh(p.add_run('\n—— 全文完 ——'), size=11, color=(0x88, 0x88, 0x88))

out = r'C:\Users\Stephen coast\Desktop\工程从零讲解_面试版.docx'
doc.save(out)
print('saved ->', out)
