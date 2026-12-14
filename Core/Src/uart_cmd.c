/**
 * 
 * 指令：
 *   F 前进/肩上   B 后退/见下   L 左移/肘伸   R 右移/肘收
 *   Q 原地左转/循迹打开   E 原地右转/监视   S 停止
 *   1~9 设速度（10%~90%）
 *   D 精调开关：10°/次 <-> 1°/次（舵机标定用）
 *  切换模式#
 */

#include "uart_cmd.h"
#include "motor.h"
#include "track.h"
#include "servo.h"

extern UART_HandleTypeDef huart1;

/* ---------- 运动参数 ---------- */
#define CMD_TIMEOUT_MS   30000 /* 30 秒没有任何指令就停车（手机彻底掉线时兜底） */
#define DEFAULT_SPEED   60     /* 开机默认速度 % */
#define TURN_SPEED      70     /* 原地转的速度 %（速度太小电机根本带不动麦轮转动） */

/* ---------- 内部状态 ---------- */
typedef enum { DIR_STOP = 0, DIR_F, DIR_B, DIR_L, DIR_R, DIR_QL, DIR_QR }
 dir_t;

static int8_t   g_speed     = DEFAULT_SPEED;
static dir_t    g_dir       = DIR_STOP;
static uint32_t g_last_tick = 0;
static uint8_t  g_rx_byte   = 0;

/* 循迹监视：按 K 开启/关闭，每 200ms 回一行 T:xxxx（左→右） */
static uint8_t  g_track_mon  = 0;
static uint32_t g_track_tick = 0;

/* 自动循迹：按 A 开/关 */
static uint8_t  g_track_auto = 0;
static int8_t   g_last_err   = 0;
static int8_t   g_last_e_dir = 0;   /* 最后一次非零偏差的符号：+1 线在右，-1 线在左 */
static uint32_t g_lost_tick  = 0;   /* 开始丢线的时刻，0 = 当前没丢线 */
#define TRACK_W_K   8      /* 误差 × 8 = 转向量，越大拐得越猛 */
#define TRACK_W_MAX 45      /* 转向量上限 % */

/* ---- 循迹速度（与手动遥控的 g_speed 独立）---- */
#define TRACK_SPEED 70      /* 直道全速（上限受 MAX_SPEED_PERCENT=80 约束）
                             * 60 → 70 先试；能稳住弯道再往 80 提 */

/* ---- 丢线处理（过弯冲出线外时）---- */
#define TRACK_LOST_SWEEP     50    /* 丢线后固定转向量 %：朝最后看到线的方向扫 */
#define TRACK_LOST_SPEED_DIV 2     /* 丢线后速度除以 2：半速找线，不再原速直冲 */
#define TRACK_LOST_TIMEOUT   800  /* 丢线超过 800ms 仍找不到 → 停车并退出循迹 */

/* ---------- 机械臂关节 ----------
 * 1 号 PA0 = 肩（MG90S）
 * 2 号 PA1 = 肘（SG90）
 * 3 号 PA2 = 夹爪（SG90）
 * 4 号 PA3 = 底座（MG90S）
 * 每个关节都限位，避免撞机械极限
 */
static uint8_t g_ang[5] = {0, 90, 90, 90, 90};

/* 还没标定：先用保守限位，宁可"够不着"也别把新舵机顶到机械死点烧掉。
 * 量出真实限位后：下限可以改小、上限可以改大。 */ 
//就这样吧没时间了
static const uint8_t ANG_MIN[5] = {0, 30, 40, 20, 40};
static const uint8_t ANG_MAX[5] = {0, 140, 120, 90, 140};

/* 关节微调步长：默认 10° 粗调；按 D 切成 1° 精调（标定"刚好夹住"时用） */
#define JOINT_STEP_COARSE  10
#define JOINT_STEP_FINE     1
static uint8_t g_fine = 0;

/* ---------- 机械臂模式 ----------
 * 1~4 号关节：肩、肘、夹爪、
 * 按 '#'（或 '*'）切换，切换时一律先停车。
 */
static uint8_t g_ui_mode = 0;
static const char MSG_FINE[]   = "\nD:FINE 1deg\n";
static const char MSG_COARSE[] = "\nD:COARSE 10deg\n";
static const char MSG_S_TRACK[] = "\nS:STOP (TRACK-OFF)\n";

static uint8_t *append_int(uint8_t *p, int v)  //数据变成字符串
{
    char tmp[4];
    int  n = 0;
    if (v < 0)
     {
         *p++ = '-';
          v = -v; 
        }
    if (v == 0) 
    {
        tmp[n++] = '0';
    }
    while (v > 0) 
    { 
        tmp[n++] = (char)('0' + v % 10); //数字加 '0'"就得到了对应的字符
        v /= 10; 
    }
    while (n > 0)
     *p++ = tmp[--n];
    return p;
}

/* 回一行关节角度：J:S90 E90 C90 B90 */
static void report_joints(void)
{
    uint8_t buf[32];
    uint8_t *p = buf;
    *p++ = 'J'; *p++ = ':';
    *p++ = 'S'; p = append_int(p, g_ang[1]);
    *p++ = ' '; *p++ = 'E'; p = append_int(p, g_ang[2]);
    *p++ = ' '; *p++ = 'C'; p = append_int(p, g_ang[3]);
    *p++ = ' '; *p++ = 'B'; p = append_int(p, g_ang[4]);
    *p++ = '\n';
    HAL_UART_Transmit(&huart1, buf, (uint16_t)(p - buf), 20);
}

/* 走 step 度：dir=+1 加、-1 减，带软限位 */
static void joint_move_n(uint8_t id, int dir, int step)
{
    int a = (int)g_ang[id] + dir * step;

    if (a < ANG_MIN[id]) 
    {
        a = ANG_MIN[id];
    }
    if (a > ANG_MAX[id]) 
    {
        a = ANG_MAX[id];
    }
    g_ang[id] = (uint8_t)a;
    servo_set(id, g_ang[id]);
}

/* 点按用：步长由 D 键在 10° / 1° 之间切换 */
static void joint_move(uint8_t id, int dir)
{
    joint_move_n(id, dir, g_fine ? JOINT_STEP_FINE : JOINT_STEP_COARSE);
}

static void joint_step(uint8_t id, int dir)
{
    joint_move(id, dir);
    report_joints();
}

/* ---- 机械臂"按住连续动" ----
 * 手机按钮按下发字母、松开发 'S'。按下时把方向记在 g_arm_dir 里，
 * 每 80ms 推进一步（粗调 2°/步 ≈ 25°/s，精调 1°/步 ≈ 12.5°/s），松手立即清零。
 *
 * 注意：计时必须用 HAL_GetTick，不能数"主循环跑了几圈"——
 * 主循环一圈只要几微秒，按圈数计数的话按住 1ms 就冲了几百格，直接顶到限位。
 */
static int8_t   g_arm_dir[5] = {0, 0, 0, 0, 0};
static uint32_t g_arm_last  = 0;

/* 手动速度（嫌快/嫌慢只改这三行）：
 *   速度 = 步长 ÷ 周期；粗调 2°/80ms ≈ 25°/s，精调 1°/80ms ≈ 12.5°/s */
#define ARM_STEP_MS      80
#define ARM_STEP_COARSE   2
#define ARM_STEP_FINE     1

static void arm_hold(uint8_t id, int8_t dir)
{
    /* 按下立刻走一步：手感"一按就动"；短按也不会因为没等到 80ms 周期而毫无反应。
     * 只在方向变化时走，避免 App 连发同一个字母时步子越走越快。 */
    if (dir && g_arm_dir[id] != dir)
    {
        joint_move_n(id, dir, g_fine ? ARM_STEP_FINE : ARM_STEP_COARSE);
        g_arm_last = HAL_GetTick();
    }
    g_arm_dir[id] = dir;
}

static void arm_release_all(void)
{
    uint8_t any = 0;
    for (uint8_t i = 1; i <= 4; i++)
    {
        if (g_arm_dir[i]) 
        { 
            g_arm_dir[i] = 0; any = 1; 
        }
    }
    if (any) 
    {
        report_joints();
    }
}

/* 走一拍；返回 1 表示这一拍有动作 */
static uint8_t arm_tick_advance(void)
{
    uint8_t any = 0;
    int     step = g_fine ? ARM_STEP_FINE : ARM_STEP_COARSE;

    for (uint8_t i = 1; i <= 4; i++)
    {
        if (g_arm_dir[i])
         { 
            joint_move_n(i, g_arm_dir[i], step);
             any = 1; 
        }
    }
    return any;
}


/* ---------- 一键动作（半自动） ----------  改成手动，自动部分作废
 * 角度都是占位值，装好臂后用 T 看数、再改这里的常量
 */
#define A_BASE_PICK   120    /* 底座朝向资源岛 */
#define A_BASE_RACK    60    /* 底座朝向料架 */
#define A_BASE_SLOT    60    /* 底座朝向兑换槽 */
#define A_SH_UP       110    /* 肩：抬起 */
#define A_SH_PICK      55    /* 肩：取块高度（伸到资源岛） */
#define A_SH_RACK      70    /* 肩：料架孔口高度（块落进车上 Ø75 孔） */
#define A_SH_DROP      70    /* 肩：放块高度（兑换槽孔口） */
#define A_EL_STRAIGHT  90    /* 肘：伸直 */
#define A_CLAW_OPEN    80    /* 夹爪：张开 */
#define A_CLAW_CLOSE   32    /* 夹爪：夹紧 */

/* 四个关节同时按比例走到目标姿态（减少总耗时，不会一个动完再动一个）
 * t[1..4] = 肩/肘/爪/底座的目标角度，0 号位不用。
 * 目标值同样先过限位。 */
static void ramp_all(const uint8_t t[5], uint16_t total_ms)//t：舵机编号
{
    uint8_t  cur[5];    //起始角度
    uint8_t  tgt[5];    //目标角度
    uint16_t n[5];      //每个舵机需要走的步数
    uint16_t nmax = 0;  //最大步数
    uint16_t i;         //舵机编号
    uint16_t s;         //步数
    uint16_t d;         //每步延时 ms

    for (i = 1; i <= 4; i++)
    {
        uint8_t v = t[i]; //v的值是目标角度
        if (v < ANG_MIN[i]) 
        { 
            v = ANG_MIN[i]; 
        }
        if (v > ANG_MAX[i])
         
        { 
            v = ANG_MAX[i]; 
        }
        tgt[i] = v;
        cur[i] = g_ang[i];
        n[i]   = (tgt[i] > cur[i]) ? (uint16_t)(tgt[i] - cur[i])
                                   : (uint16_t)(cur[i] - tgt[i]);
        if (n[i] > nmax)
        {
         nmax = n[i];
        }
    }
    if (nmax == 0) 
    return;

    d = (uint16_t)(total_ms / nmax);
    if (d < 6)
    {
          d = 6;
    }
   

    for (s = 1; s <= nmax; s++)
    {
        for (i = 1; i <= 4; i++)
        {
            int32_t v;
            if (n[i] == 0)
             continue;
            v = (int32_t)cur[i] + ((int32_t)((tgt[i] > cur[i]) ? 1 : -1) 
            * (int32_t)s * (int32_t)n[i])  
            / (int32_t)nmax;
            if (v < 0)  
            {
                v = 0;
            }
            if (v > 255)
            {
                v = 255;
            } 
            g_ang[i] = (uint8_t)v;
            servo_set(i, (uint8_t)v);
        }
        HAL_Delay(d);
    }
    for (i = 1; i <= 4; i++)
    {
        g_ang[i] = tgt[i];
        servo_set(i, tgt[i]);
    }
}


static void stop_all(void);

/* U：岛 → 车上料架（一次按完，约 3.8 秒）实际操作：4.2s左右
 * 伸向岛 → 夹紧 → 抬起 → 转到料架 → 降到孔口 → 松开 → 抬起收回 */
static void pose_take(void)
{
    const char *m = "\nU:TAKE ISLAND->RACK\n";
    uint8_t a[5];
    HAL_UART_Transmit(&huart1, (uint8_t *)m,
                      (uint16_t)(sizeof("\nU:TAKE ISLAND->RACK\n") - 1), 20);

    g_track_auto = 0;          /* 动作期间退出循迹：动作结束车不会自己再跑 */
    g_dir = DIR_STOP;
    stop_all();
    HAL_Delay(80);

    /* 1. 伸向资源岛：底座转过去、肘伸直、爪张开、肩压低 */
    a[4] = A_BASE_PICK;
    a[2] = A_EL_STRAIGHT;
    a[3] = A_CLAW_OPEN;
    a[1] = A_SH_PICK;
    ramp_all(a, 750);
    HAL_Delay(120);

    /* 2. 夹紧 */
    a[3] = A_CLAW_CLOSE;
    ramp_all(a, 280);
    HAL_Delay(120);

    /* 3. 抬起，离开资源岛 */
    a[1] = A_SH_UP;
    ramp_all(a, 480);

    /* 4. 转到车上的料架上方 */
    a[4] = A_BASE_RACK;
    ramp_all(a, 600);

    /* 5. 降到料架孔口（块底离孔口 10~20mm，靠重力落） */
    a[1] = A_SH_RACK;
    ramp_all(a, 450);
    HAL_Delay(120);

    /* 6. 松开，块落进 Ø75 孔 */
    a[3] = A_CLAW_OPEN;
    ramp_all(a, 260);
    HAL_Delay(160);

    /* 7. 抬起收回 */
    a[1] = A_SH_UP;
    ramp_all(a, 480);

    report_joints();
}

/* C：车上料架 → 兑换槽（一次按完，约 3.9 秒）
 * 转到料架 → 夹起 → 抬起 → 转到槽 → 降下 → 松开 → 抬起收回 */
static void pose_drop(void)
{
    const char *m = "\nC:DROP RACK->SLOT\n";
    uint8_t a[5];
    HAL_UART_Transmit(&huart1, (uint8_t *)m,
                      (uint16_t)(sizeof("\nC:DROP RACK->SLOT\n") - 1), 20);

    g_track_auto = 0;          /* 动作期间退出循迹：动作结束车不会自己再跑 */
    g_dir = DIR_STOP;
    stop_all();
    HAL_Delay(80);

    /* 1. 转到料架上方并把肩降到孔口 */
    a[4] = A_BASE_RACK;
    a[2] = A_EL_STRAIGHT;
    a[3] = A_CLAW_OPEN;
    a[1] = A_SH_RACK;
    ramp_all(a, 600);
    HAL_Delay(120);

    /* 2. 夹紧，把块从料架里夹起来 */
    a[3] = A_CLAW_CLOSE;
    ramp_all(a, 280);
    HAL_Delay(120);

    /* 3. 抬起，离开料架 */
    a[1] = A_SH_UP;
    ramp_all(a, 480);

    /* 4. 转到兑换槽上方 */
    a[4] = A_BASE_SLOT;
    ramp_all(a, 600);

    /* 5. 降到孔口上方（不塞进孔里，免得撞边） */
    a[1] = A_SH_DROP;
    ramp_all(a, 450);
    HAL_Delay(180);

    /* 6. 松开，块落进兑换槽 */
    a[3] = A_CLAW_OPEN;
    ramp_all(a, 260);
    HAL_Delay(220);

    /* 7. 抬起收回 */
    a[1] = A_SH_UP;
    ramp_all(a, 480);

    report_joints();
}

/* 回一行循迹状态，例如 "T:1010 e=-3 w=-24"
 * e = 偏差（负=线在左，正=线在右），w = 算出来的转向量（负=左转，正=右转）
 * 没有轮子也能看：探头压黑纸，直接读 e 和 w 就知道方向对不对 */
static void track_report(void)
{
    uint8_t  st = track_read();
    uint8_t  buf[32];
    uint8_t *p = buf;
    int      i;
    int      e;
    int      w;

    *p++ = 'T';
    *p++ = ':';
    for (i = 3; i >= 0; i--)
    {
        *p++ = (char)('0' + ((st >> i) & 0x01));
    }

    e = track_error();
    w = e * TRACK_W_K;
    if (w >  TRACK_W_MAX) 
    {
        w =  TRACK_W_MAX;
    }
    if (w < -TRACK_W_MAX) 
    {
        w = -TRACK_W_MAX;
    } 

    *p++ = ' '; *p++ = 'e'; *p++ = '=';
    p = append_int(p, e);
    *p++ = ' '; *p++ = 'w'; *p++ = '=';
    p = append_int(p, w);
    *p++ = '\n';

    HAL_UART_Transmit(&huart1, buf, (uint16_t)(p - buf), 20);
}

/* 按麦轮公式把 vx/vy/w 分给四个轮子
 *   vx：前后
 *   vy：左右
 *   w ：旋转
 *
 * 实测装车（2026-11-24）：前进正确，但 Q/E 转向和 L/R 平移都是反的，
 * 说明左右两侧的电机和预想镜像了（内部接线 M1/M2、M3/M4 左右对调）。
 * 处理办法：整体取镜像，把 vy 和 w 一起取负号，前进 / 后退不受影响。
 *
 *   前进  vx>0  → 四轮全 +vx
 *   左移  vy<0  → 左前退回、右前前进、左后前进、右后退回
 *   w < 0 = 左转，w > 0 = 右转
 */
static void mecanum(int vx, int vy, int w)  
{
    int m1 = vx + vy - w;        /* 左后 */
    int m2 = vx - vy + w;        /* 右后 */
    int m3 = vx - vy - w;        /* 左前 */     
    int m4 = vx + vy + w;        /* 右前 */
    int peak = 0, a;



    /* 找出四个轮子里绝对值最大的那个 */
    a = (m1 >= 0) ? m1 : -m1; if (a > peak) peak = a;
    a = (m2 >= 0) ? m2 : -m2; if (a > peak) peak = a;
    a = (m3 >= 0) ? m3 : -m3; if (a > peak) peak = a;
    a = (m4 >= 0) ? m4 : -m4; if (a > peak) peak = a;

    /* 超过限速时四个轮子一起等比缩小：
     * 如果让 motor_set 各自限幅，快的轮子先到顶、慢的还被减小，
     * 车的实际运动方向就歪了（高速过弯时尤其明显） */
    if (peak > MAX_SPEED_PERCENT)
    {
        m1 = m1 * MAX_SPEED_PERCENT / peak;
        m2 = m2 * MAX_SPEED_PERCENT / peak;
        m3 = m3 * MAX_SPEED_PERCENT / peak;
        m4 = m4 * MAX_SPEED_PERCENT / peak;
    }

    motor_set(1, m1);
    motor_set(2, m2);
    motor_set(3, m3);
    motor_set(4, m4);
}

static void stop_all(void)
{
    motor_all_stop();
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);   /* 灯灭 = 停止 */
}

/* 按当前方向 + 速度输出 */
static void apply(void)
{
    int s = g_speed;

    if (g_dir == DIR_STOP)
    {
        stop_all();
        return;
    }

    switch (g_dir)
    {
    case DIR_F:  mecanum(+s,  0,  0);
     break;
    case DIR_B:  mecanum(-s,  0,  0); 
    break;
    case DIR_L:  mecanum( 0, -s,  0); 
    break;
    case DIR_R:  mecanum( 0, +s,  0); 
    break;
    case DIR_QL: mecanum( 0,  0, -TURN_SPEED); 
    break;
    case DIR_QR: mecanum( 0,  0, +TURN_SPEED); 
    break;
    default:     break;
    }

    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET); /* 灯亮 = 在动 */
    g_last_tick = HAL_GetTick();
}

/* 单电机自检：M1 → M2 → M3 → M4 轮流低速转 1 秒
 * 用来看清"哪个电机是 M1~M4"，不用轮子也能分辨四个通道。
 * 整段阻塞约 6 秒，所以先停车、先退出循迹 */
//检测时候用，正式比赛不用
static void motor_selftest(void)
{
    uint8_t buf[4];
    int     i;

    g_track_auto = 0;
    g_dir        = DIR_STOP;
    stop_all();
    HAL_Delay(300);

    for (i = 1; i <= 4; i++)
    {
        motor_set(i, 80);                    /* 80% 速度：低速带不动麦轮，会只响不转 */

        buf[0] = '\n';
        buf[1] = 'M';
        buf[2] = (uint8_t)('0' + i);
        buf[3] = '\n';
        HAL_UART_Transmit(&huart1, buf, 4, 20);

        HAL_Delay(1000);
        motor_set(i, 0);
        HAL_Delay(300);
    }

    stop_all();
}

/* ---------- 单字节指令处理 ---------- */
static void handle_byte(uint8_t c)
{
    uint8_t echo = c;

    /* 回显，手机端能看到板子收到了什么，方便调试 */
    HAL_UART_Transmit(&huart1, &echo, 1, 10);

    /* ---- 模式切换：'#'  在「走位」和「机械臂」之间切换 ---- */
    if (c == '#' )
    {
        g_ui_mode = (uint8_t)!g_ui_mode;
        g_track_auto = 0;               /* 切模式一律退出循迹 */
        g_dir = DIR_STOP;
        arm_release_all();              /* 清掉"按住"方向，免得切回来后关节自己接着动 */
        stop_all();
        /* 只报当前模式，不发整段按键说明（每次切换刷 3 行，用过两遍就是噪音） */
        if (g_ui_mode)
            HAL_UART_Transmit(&huart1, (uint8_t *)"\nM:ARM\n", 7, 20);
        else
            HAL_UART_Transmit(&huart1, (uint8_t *)"\nM:WHEEL\n", 9, 20);
        report_joints();
        return;
    }

    /* ---- 机械臂模式：同样的 11 个按键，映射到四个关节 ---- */
    if (g_ui_mode)
    {
        switch (c)
        {
        /* 按下 = 开始连续动；松开发 'S' = 停 */
        case 'F': case 'f': arm_hold(1, +1); 
        break;   /* 肩 上 */
        case 'B': case 'b': arm_hold(1, -1); 
        break;   /* 肩 下 */
        case 'L': case 'l': arm_hold(2, +1);
         break;   /* 肘 伸 */
        case 'R': case 'r': arm_hold(2, -1); 
        break;   /* 肘 收 */
        case 'Q': case 'q': arm_hold(3, +1); 
        break;   /* 爪 开 */
        case 'E': case 'e': arm_hold(3, -1); 
        break;   /* 爪 合 */
        case 'S': case 's':   arm_release_all(); /* 松手：全停 */
        break;

        /* 底座：点按一步 20°（行程 30~150，6 下转满）。
         * 复用 A/K 两个键，走位模式下它们仍是「循迹开关 / 循迹监视」。
         * 肩肘爪仍按 10°（精调时 1°），只有底座走 2 步。
         */
        case 'A': case 'a': joint_move(4, +1); joint_step(4, +1); 
        break; /* 底座 左 20° */
        case 'K': case 'k': joint_move(4, -1); joint_step(4, -1); 
        break; /* 底座 右 20° */
        case 'U': case 'u': report_joints();   
        break; /* 查角度 */
        case 'Z': case 'z':  arm_release_all();    servo_center_all();   /* 全部回中（机械臂模式下也能用） */ 
            
            g_ang[1] = g_ang[2] = g_ang[3] = g_ang[4] = 90;
            {
                const char *msg = "\nZ:CENTER\n";
                HAL_UART_Transmit(&huart1, (uint8_t *)msg, 10, 20);
            }
            report_joints();
            break;
        case 'D': case 'd':  /* 10° / 1° 精调 */
            g_fine = (uint8_t)!g_fine;
            HAL_UART_Transmit(&huart1,
                              (uint8_t *)(g_fine ? MSG_FINE : MSG_COARSE),
                              (uint16_t)((g_fine ? sizeof(MSG_FINE) : sizeof(MSG_COARSE)) - 1), 20);
            break;
        default: break;
        }
        return;
    }

    switch (c)
    {
    case 'F': case 'f':  g_dir = DIR_F;  apply(); 
    break;
    case 'B': case 'b':  g_dir = DIR_B;  apply(); 
    break;
    case 'L': case 'l':  g_dir = DIR_L;  apply(); 
    break;
    case 'R': case 'r':  g_dir = DIR_R;  apply();
     break;
    case 'Q': case 'q':  g_dir = DIR_QL; apply(); 
    break;
    case 'E': case 'e':  g_dir = DIR_QR; apply(); 
    break;
    case 'S': case 's':                     /* 停止：循迹模式下也是真停 */
        g_dir = DIR_STOP;
        if (g_track_auto)
        {
            g_track_auto = 0;               /* 不退出的话 10ms 后又被循迹驱动起来 */
            HAL_UART_Transmit(&huart1, (uint8_t *)MSG_S_TRACK,
                              (uint16_t)(sizeof(MSG_S_TRACK) - 1), 20);
        }
        apply();
        break;

    case 'K': case 'k':                     /* 循迹监视 开/关 */
        g_track_mon = (uint8_t)!g_track_mon;
        {
            const char *msg = g_track_mon ? "\nK:ON\n" : "\nK:OFF\n";
            HAL_UART_Transmit(&huart1, (uint8_t *)msg, g_track_mon ? 6 : 7, 20);
        }
        if (g_track_mon) track_report();
        break;

    case '0':                               /* 单电机自检：M1→M2→M3→M4 轮流转 1 秒 */
        motor_selftest();
        break;

    case 'V': case 'v':  servo_sweep(1); 
    break;   /* 测试：肩 */
    case 'W': case 'w':  servo_sweep(2); 
    break;   /* 测试：肘 */
    case 'X': case 'x':  servo_sweep(3); 
    break;   /* 测试：夹爪 */
    case 'Y': case 'y':  servo_sweep(4); 
    break;   /* 测试：底座 */
    case 'Z': case 'z':                            /* 全部回中 */
        servo_center_all();
        g_ang[1] = g_ang[2] = g_ang[3] = g_ang[4] = 90;
        {
            const char *msg = "\nZ:CENTER\n";
            HAL_UART_Transmit(&huart1, (uint8_t *)msg, 10, 20);
        }
        report_joints();
        break;

    /* ---- 关节手动微调：每组 ±10°（按 D 切 1°），带限位 ---- */
    case 'G': joint_step(4, +1); 
    break;    /* 底座 + */
    case 'H': joint_step(4, -1); 
    break;    /* 底座 - */
    case 'I': joint_step(1, +1); 
    break;    /* 肩   + */
    case 'J': joint_step(1, -1); 
    break;    /* 肩   - */
    case 'M': joint_step(2, +1); 
    break;    /* 肘   + */
    case 'N': joint_step(2, -1); 
    break;    /* 肘   - */
    case 'O': joint_step(3, +1); 
    break;    /* 夹爪 开 */
    case 'P': joint_step(3, -1); 
    break;    /* 夹爪 合 */
    case 'T': report_joints(); 
    break;      /* 查询当前角度 */

    /* ---- 精调开关：10° 粗调 <-> 1° 精调 ---- */
    case 'D': case 'd':
        g_fine = (uint8_t)!g_fine;
        HAL_UART_Transmit(&huart1,
                          (uint8_t *)(g_fine ? MSG_FINE : MSG_COARSE),
                          (uint16_t)((g_fine ? sizeof(MSG_FINE) : sizeof(MSG_COARSE)) - 1), 20);
        report_joints();
        break;

    /* ---- 取放块（半自动，手动模式下的一次定型动作） ---- */   //最后也没有用上，角度啥的都是凭感觉填的，随缘吧
    case 'U': case 'u': pose_take();
     break;   /* 取块姿态：伸向岛 → 夹紧 → 抬起 */
    case 'C': case 'c': pose_drop(); 
    break;   /* 放块姿态：转到槽 → 下降 → 松开 */

    /* ---- 自动循迹 开/关 ---- */
    case 'A': case 'a':
        g_track_auto = (uint8_t)!g_track_auto;
        if (g_track_auto)
        {
            g_last_err   = 0;
            g_last_e_dir = 0;
            g_lost_tick  = 0;
            g_dir = DIR_STOP;
            apply();                       /* 先停住，等下一轮循迹接管 */
            {
                const char *msg = "\nA:TRACK-ON\n";
                HAL_UART_Transmit(&huart1, (uint8_t *)msg, 12, 20);
            }
        }
        else
        {
            g_dir = DIR_STOP;
            stop_all();
            {
                const char *msg = "\nA:TRACK-OFF\n";
                HAL_UART_Transmit(&huart1, (uint8_t *)msg, 13, 20);
            }
        }
        break;

    default:
        if (c >= '1' && c <= '9')
        {
            g_speed = (int8_t)((c - '0') * 10);
            if (g_speed > MAX_SPEED_PERCENT)
                g_speed = MAX_SPEED_PERCENT;
            if (g_speed < 10)
                g_speed = 10;
            apply();                 /* 正在动时立刻换速 */
        }
        break;
    }
}

void uart_cmd_init(void)
{
    g_speed     = DEFAULT_SPEED;
    g_dir       = DIR_STOP;
    g_last_tick = HAL_GetTick();
    track_init();                    /* PA4/PA5/PA8/PA11 上拉输入 */
    servo_init();                    /* PA0~PA3 四路 50Hz PWM */
    stop_all();                      /* 上电先确保不动 */
}

void uart_cmd_poll(void)
{
    /* 1) 看有没有新字节（超时 0 = 不阻塞） */
    if (HAL_UART_Receive(&huart1, &g_rx_byte, 1, 0) == HAL_OK)
    {
        handle_byte(g_rx_byte);
    }

    /* 1.5) 机械臂"按住连续动"：按时间每 80ms 推进一步（粗调 2°、精调 1°） */
    if (g_ui_mode)
    {
        if (HAL_GetTick() - g_arm_last >= ARM_STEP_MS)
        {
            g_arm_last = HAL_GetTick();
            arm_tick_advance();
        }
    }
    else
    {
        g_arm_last = HAL_GetTick();
    }

    /* 2) 循迹监视：每 200ms 回一行状态 */
    if (g_track_mon && (HAL_GetTick() - g_track_tick > 200))
    {
        g_track_tick = HAL_GetTick();
        track_report();
    }

    /* 2.5) 自动循迹：每 10ms 修正一次 */
    if (g_track_auto)
    {
        static uint32_t last_track = 0;
        uint8_t raw;
        int8_t  e;
        int     w;

        if (HAL_GetTick() - last_track < 10) 
        {
            return;  //结束
        }
        last_track = HAL_GetTick();

        raw = track_read();
        if (raw == 0x0F)          /* 四个都是白：线丢了 */
        {
            /* ① 第一次发现丢线，记下时刻 */
            if (g_lost_tick == 0)
            {
                g_lost_tick = HAL_GetTick();
            }

            /* ② 找太久还找不到：停车并退出循迹，不原地转圈 ,正式比赛出现，循迹多次停在半路*/
            if (HAL_GetTick() - g_lost_tick > TRACK_LOST_TIMEOUT)
            {
                g_track_auto = 0;
                g_lost_tick  = 0;
                stop_all();
                {
                    const char *msg = "\nL:LOST-STOP\n";
                    HAL_UART_Transmit(&huart1, (uint8_t *)msg, 13, 20);
                }
                return;  //结束
            }

            /* ③ 半速 + 朝最后看到线的方向固定扫（不再原速直冲） */
            
            w = -(int)g_last_e_dir * TRACK_LOST_SWEEP;   /* 符号规则与下面正常循迹一致 */
            mecanum(TRACK_SPEED / TRACK_LOST_SPEED_DIV, 0, w);
            HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET);
            g_last_tick = HAL_GetTick();
            return;
        }

        g_lost_tick = 0;          /* 看到线了：丢线计时清零 */

        if (raw == 0x09)          /* 1001：中间两路同时压线，左右权重抵消，方向不可辨
                                   * 真赛道线宽 30mm > 中间两路间距，弯道上会长时间停在这个状态
                                   * 对策：按上一次明显偏离的方向继续微转，直到外侧探头压线 */
        {
            if (g_last_err >= 2)      
             {
                e = 1;
            }
            else if (g_last_err <= -2) 
           {
             e = -1;
            }
            else                      
             e = 0;   /* 之前就很正，直行 */
        }
        else
        {
            e = track_error();
            g_last_err = e;
        }

        /* 记住最后确定的偏线方向，丢线时据此找回 */
        if (e > 0)     
        {
            g_last_e_dir =  1;
        }
        else if (e < 0) 
        {
            g_last_e_dir = -1;
        }
        /* e == 0 时保持不变，沿用上一次的方向 */

        /* 转向量符号：e>0 表示线偏右（S1/S2 压线），应当右转；
         * 而 mecanum() 里 w>0 是左转（左侧两轮后退、右侧前进），所以这里取负号 */
        w = -(int)e * TRACK_W_K;
        if (w >  TRACK_W_MAX)
        {
            w =  TRACK_W_MAX;
        }
        if (w < -TRACK_W_MAX) 
        {
            w = -TRACK_W_MAX;
        }

        /* 弯道自动降速：直道全速，偏差越大速度越低 */
        {
            int spd = TRACK_SPEED;
            int ae  = (e >= 0) ? (int)e : -(int)e;
            if (ae >= 3) 
            {
                spd = TRACK_SPEED * 70 / 100;
            }
            else if (ae == 2) 
            {
                spd = TRACK_SPEED * 80 / 100;
            }
            else if (ae == 1) 
            {
                spd = TRACK_SPEED * 90 / 100;
            }
            mecanum(spd, 0, w);
        }
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET);
        g_last_tick = HAL_GetTick();
        return;                    /* 循迹模式下不再走断连保护 */
    }

    /* 3) 可选断连保护（CMD_TIMEOUT_MS=0 时不启用） */
#if CMD_TIMEOUT_MS > 0
    if (g_dir != DIR_STOP && (HAL_GetTick() - g_last_tick > CMD_TIMEOUT_MS))
    {
        g_dir = DIR_STOP;
        stop_all();
    }
#endif
}
