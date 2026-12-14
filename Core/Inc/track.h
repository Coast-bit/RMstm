/**
 * track.h —— 亚博 4 路循迹模块（TCRT5000 ×4）
 *
 * 接线：VCC→5V  GND→GND
 *       S1→PA4  S2→PA5  S3→PA8  S4→PA11
 *
 * 输出：数字量，压黑线一种电平，压白底相反电平
 */
#ifndef __TRACK_H
#define __TRACK_H

#ifdef __cplusplus
extern "C" {
#endif

#include "main.h"

#define TRACK_PIN_S1   GPIO_PIN_4    /* PA4  */
#define TRACK_PIN_S2   GPIO_PIN_5    /* PA5  */
#define TRACK_PIN_S3   GPIO_PIN_8    /* PA8  */
#define TRACK_PIN_S4   GPIO_PIN_11   /* PA11 */

void    track_init(void);      /* 配 4 个脚为上拉输入 */
uint8_t track_read(void);      /* 返回 4 位：bit3=M1(左) … bit0=M4(右) */
int8_t  track_error(void);     /* 偏差：负=偏左，正=偏右，0=正中 */

#ifdef __cplusplus
}
#endif

#endif /* __TRACK_H */
