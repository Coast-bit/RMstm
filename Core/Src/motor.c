/**
 * motor.c —— 4 路直流电机（L298N × 2 片）驱动
 *
 * 引脚分配（全部避开 SWD / 晶振）：
 *   M1：PWM = PA6 (TIM3_CH1)   方向 = PB5 / PB6
 *   M2：PWM = PA7 (TIM3_CH2)   方向 = PB7 / PB8
 *   M3：PWM = PB0 (TIM3_CH3)   方向 = PB9 / PB10
 *   M4：PWM = PB1 (TIM3_CH4)   方向 = PB11 / PB12
 *
 * PWM：TIM3，PSC = 71，ARR = 99 → 72MHz / 72 / 100 = 10 kHz
 *      CCR = 占空比百分数（0~100）
 *
 * 接线注意：
 *   1) L298N 的 ENA/ENB 跳线帽必须拔掉，否则 PWM 不生效（电机一直全速）
 *   2) 电池负极、L298N GND、STM32 GND 必须共地
 *   3) 电机两根线接 OUT1/OUT2（不分正负，转反了在 motor_set 里传负数即可）
 */

#include "motor.h"

/* ---- 每个电机的 方向脚 ---- */
static GPIO_TypeDef *const DIR_PORT[4] = { GPIOB, GPIOB, GPIOB, GPIOB };  //啰嗦了
static const uint16_t      DIR_IN1 [4] = { GPIO_PIN_5,  GPIO_PIN_7,  GPIO_PIN_9,  GPIO_PIN_11 };
static const uint16_t      DIR_IN2 [4] = { GPIO_PIN_6,  GPIO_PIN_8,  GPIO_PIN_10, GPIO_PIN_12 };

/* ---- 每个电机的 PWM 通道 ---- */
static volatile uint32_t *const PWM_CCR[4] = { &TIM3->CCR1, &TIM3->CCR2, &TIM3->CCR3, &TIM3->CCR4 };

/* 把一个 0~100 的占空比写进对应的 CCR */
static void pwm_write(int id, int duty)
{
    if (duty < 0)   
    duty = 0;
    if (duty > 100) 
    {
        duty = 100;
    }
    *PWM_CCR[id] = (uint32_t)duty;
}

void motor_init(void)
{
    GPIO_InitTypeDef gpio = {0};

    /* 1) 开时钟：GPIOA / GPIOB / TIM3 */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_TIM3_CLK_ENABLE();

    /* 2) PWM 四个脚 → 复用推挽输出 */
    gpio.Mode  = GPIO_MODE_AF_PP;
    gpio.Speed = GPIO_SPEED_FREQ_HIGH;
    gpio.Pin   = GPIO_PIN_6 | GPIO_PIN_7;      /* PA6 = TIM3_CH1, PA7 = TIM3_CH2 */
    HAL_GPIO_Init(GPIOA, &gpio);
    gpio.Pin   = GPIO_PIN_0 | GPIO_PIN_1;      /* PB0 = TIM3_CH3, PB1 = TIM3_CH4 */
    HAL_GPIO_Init(GPIOB, &gpio);

    /* 3) 八个方向脚 → 普通推挽输出，先全部拉低 */
    gpio.Mode = GPIO_MODE_OUTPUT_PP;
    gpio.Pull = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    gpio.Pin = GPIO_PIN_5  | GPIO_PIN_6  | GPIO_PIN_7  | GPIO_PIN_8 |
               GPIO_PIN_9  | GPIO_PIN_10 | GPIO_PIN_11 | GPIO_PIN_12;
    HAL_GPIO_Init(GPIOB, &gpio);
    HAL_GPIO_WritePin(GPIOB, gpio.Pin, GPIO_PIN_RESET);

    /* 4) TIM3 → 10 kHz，4 通道 PWM 模式 1 */
    TIM3->CR1   = 0;                                  /* 先停 */
    TIM3->PSC   = 71;                             /* 72MHz / 72 = 1MHz */
    TIM3->ARR   = 99;                            /* 1MHz / 100 = 10kHz */
    TIM3->CNT   = 0;

    TIM3->CCMR1 = (6u << 4)  | (1u << 3)              /* CH1: PWM1 + 预装载 */
                | (6u << 12) | (1u << 11);            /* CH2: PWM1 + 预装载 */
    TIM3->CCMR2 = (6u << 4)  | (1u << 3)              // CH3  同上
                | (6u << 12) | (1u << 11);            /* CH4 */

    TIM3->CCR1 = 0;  TIM3->CCR2 = 0;  TIM3->CCR3 = 0;  TIM3->CCR4 = 0;

    TIM3->CCER  = TIM_CCER_CC1E | TIM_CCER_CC2E   
                | TIM_CCER_CC3E | TIM_CCER_CC4E;

    TIM3->CR1   = TIM_CR1_ARPE | TIM_CR1_CEN;         /* 自动重装 + 启动 */
}

void motor_set(int id, int speed)
{
    if (id < 1 || id > 4) 
    {
        return;
    }

    int idx = id - 1;

    /* 限速 */
    if (speed >  MAX_SPEED_PERCENT) 
    {
    speed =  MAX_SPEED_PERCENT;
    }
    if (speed < -MAX_SPEED_PERCENT) 
    {
        speed = -MAX_SPEED_PERCENT;
    }

    if (speed > 0)
    {
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN1[idx], GPIO_PIN_SET);
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN2[idx], GPIO_PIN_RESET);
    }
    else if (speed < 0)
    {
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN1[idx], GPIO_PIN_RESET);
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN2[idx], GPIO_PIN_SET);
    }
    else
    {
        /* 滑行停止：两脚都低，电机两端断开 */
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN1[idx], GPIO_PIN_RESET);
        HAL_GPIO_WritePin(DIR_PORT[idx], DIR_IN2[idx], GPIO_PIN_RESET);
    }

    pwm_write(idx, speed >= 0 ? speed : -speed);
}

void motor_all_stop(void)
{
    for (int i = 1; i <= 4; i++) 
    {
        motor_set(i, 0);
    }
}
