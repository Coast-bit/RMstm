/**
 * track.c —— 亚博 4 路循迹模块读取
 *
 * 接线：VCC→5V  GND→GND
 *       S1→PA4  S2→PA5  S3→PA8  S4→PA11
 * // 0x0F	1111	四个全白 = 丢线
 * 0x09	1001	中间两路压线（线压在车中心）  
   0x0E	1110	只有最左边压线（e=-3 的来源）
   0x07	0111	只有最右边压线（e=+3）
 */
#include "track.h"

void track_init(void)
{
    GPIO_InitTypeDef g = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();

    g.Pin  = TRACK_PIN_S1 | TRACK_PIN_S2 | TRACK_PIN_S3 | TRACK_PIN_S4;
    g.Mode = GPIO_MODE_INPUT;
    g.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOA, &g);
}

uint8_t track_read(void)
{
    uint8_t s1 = (HAL_GPIO_ReadPin(GPIOA, TRACK_PIN_S1) == GPIO_PIN_SET) ? 1 : 0;
    uint8_t s2 = (HAL_GPIO_ReadPin(GPIOA, TRACK_PIN_S2) == GPIO_PIN_SET) ? 1 : 0;
    uint8_t s3 = (HAL_GPIO_ReadPin(GPIOA, TRACK_PIN_S3) == GPIO_PIN_SET) ? 1 : 0;
    uint8_t s4 = (HAL_GPIO_ReadPin(GPIOA, TRACK_PIN_S4) == GPIO_PIN_SET) ? 1 : 0;

    /* 接线顺序是实测出来的（挡住单个探头、看蓝牙回显 T:xxxx）：
     * 物理左 → 右 依次接的是 S4, S3, S1, S2，不是模块丝印的 S1~S4 */
    return (uint8_t)((s4 << 3) | (s3 << 2) | (s1 << 1) | s2);
}

/* 加权平均：左到右权重 -3 -1 +1 +3
 * 返回负=车偏左（要往右打），正=车偏右（要往左打）
 * 极性：黑=0（压到线），白=1 */
#define TRACK_ACTIVE   0

int8_t track_error(void)
{
    static const int8_t w[4] = { -3, -1, +1, +3 };
    int8_t  sum = 0;
    int8_t  cnt = 0;
    uint8_t v   = track_read();
    int     i;

    for (i = 0; i < 4; i++)
    {
        uint8_t bit = (v >> (3 - i)) & 0x01; //保留最后一位
        if (bit == TRACK_ACTIVE)
        {
            sum += w[i];
            cnt++;
        }
    }

    if (cnt == 0)
     return 0;          /* 一个都没压到线：按直行处理 */

    return (int8_t)(sum / cnt);  //求平均数
}
