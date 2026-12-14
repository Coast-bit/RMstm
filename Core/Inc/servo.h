/**
 * servo.h —— 4 路舵机 PWM（TIM2 CH1~CH4）
 *
 * 通道分配：
 *   1 -> PA0  肩
 *   2 -> PA1  肘
 *   3 -> PA2  夹爪
 *   4 -> PA3  底座
 *
 * 50Hz，脉宽 1ms~2ms 对应 0°~180°（SG90/MG90S 的标准行程）
 */
#ifndef __SERVO_H
#define __SERVO_H

#include <stdint.h>

void servo_init(void);
void servo_set(uint8_t id, uint8_t angle);   /* id: 1~4, angle: 0~180 */
void servo_center_all(void);
void servo_sweep(uint8_t id);                 /* 测试用：0->180->0 */

#endif
