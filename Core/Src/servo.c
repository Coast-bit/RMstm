/**
 * servo.c —— 4 路舵机 PWM（TIM2 CH1~CH4，PA0~PA3）
 *
 * 时基：72MHz / (PSC+1=72) = 1MHz，计数 1us
 *       ARR = 19999 -> 20ms 周期 = 50Hz
 *     id:1--肩 2--肘 3--夹爪 4--地盘 
 */

#include "servo.h"
#include "stm32f1xx_hal.h"

static uint8_t g_angle[5] = {0, 90, 90, 90, 90};//小乔四：下标就代表舵机编号

/* 角度 -> CCR 值：0°=1000us、180°=2000us；1MHz 计数下 CCR 数值就是微秒数 */
static uint16_t angle_to_ccr(uint8_t angle)
{
    if (angle > 180) 
    {
        angle = 180;
    }
    return (uint16_t)(1000 + (uint16_t)angle * 1000 / 180);//把脉宽映射到 1000~2000us，换算成角度
}

void servo_init(void)
{
    GPIO_InitTypeDef gpio = {0};//先初始化结构体为0，避免出现垃圾数据
    uint8_t i;

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_TIM2_CLK_ENABLE();

    /* PA0~PA3 复用推挽 */
    gpio.Pin   = GPIO_PIN_0 | GPIO_PIN_1 | GPIO_PIN_2 | GPIO_PIN_3;
    gpio.Mode  = GPIO_MODE_AF_PP;
    gpio.Speed = GPIO_SPEED_FREQ_HIGH;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* 时基：1MHz，20ms */
    TIM2->PSC = 71;
    TIM2->ARR = 19999;

    /* 4 通道 PWM1 */
    TIM2->CCMR1 = (6 << 4) | (6 << 12);      /* CH1/CH2: PWM mode 1, preload */
    TIM2->CCMR2 = (6 << 4) | (6 << 12);      /* CH3/CH4 */
    TIM2->CCER  = 0x0001 | 0x0010 | 0x0100 | 0x1000;  /* 4 通道使能，高电平有效 */
    TIM2->CR1  |= 0x0080;                    /* ARPE */
    TIM2->CR1  |= 0x0001;                    /* 启动 */

    for (i = 1; i <= 4; i++)
    {
        servo_set(i, 90);                /* 先全部回中位 */  //Z
    }
}

void servo_set(uint8_t id, uint8_t angle)
{
    if (id < 1 || id > 4)
     return;
    if (angle > 180) 
    {
        angle = 180;
    }
    g_angle[id] = angle;

    switch (id)
    {
    case 1: TIM2->CCR1 = angle_to_ccr(angle); 
    break;
    case 2: TIM2->CCR2 = angle_to_ccr(angle); 
    break;
    case 3: TIM2->CCR3 = angle_to_ccr(angle); 
    break;
    case 4: TIM2->CCR4 = angle_to_ccr(angle); 
    break;
    default: break;
    }
}

void servo_center_all(void)
{
    uint8_t i;
    for (i = 1; i <= 4; i++) 
    servo_set(i, 90);
}

/* 测试用：在 20~160° 之间往返，避开机械极限（0/180 容易顶死） */
void servo_sweep(uint8_t id)
{
    int a;

    for (a = 20; a <= 160; a += 5)
    {
        servo_set(id, (uint8_t)a);
        HAL_Delay(25);
    }
    for (a = 160; a >= 20; a -= 5)
    {
        servo_set(id, (uint8_t)a);
        HAL_Delay(25);
    }
    servo_set(id, 90);
}
