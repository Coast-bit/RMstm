/**
 * motor.h —— 4 路直流电机（L298N × 2 片）驱动
 *
 * 速度范围：-100 ~ +100（负数反转，0 为滑行停止）
 * 已内置限速：MAX_SPEED_PERCENT（默认 55，对应 280 转电机约 0.65 m/s）
 */
#ifndef __MOTOR_H
#define __MOTOR_H

#ifdef __cplusplus
extern "C" {
#endif

#include "main.h"

/* 限速：280rpm 的 370 电机满速约 1.17 m/s，压到 80% 约 0.94 m/s */
#define MAX_SPEED_PERCENT 80

void motor_init(void);                 /* 初始化 PWM + 方向脚，上电调一次 */
void motor_set(int id, int speed);     /* id: 1~4, speed: -100~100 */
void motor_all_stop(void);             /* 四路全部滑行停止 */

#ifdef __cplusplus
}
#endif

#endif /* __MOTOR_H */
