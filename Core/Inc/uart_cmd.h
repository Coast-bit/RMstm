/**
 * uart_cmd.h —— 蓝牙串口指令接收与解析（USART1）
 *
 * 指令表（手机发单个字符即可）：
 *   F  前进          B  后退
 *   L  左平移        R  右平移
 *   Q  原地左转      E  原地右转
 *   S  停车
 *   1~9  速度档位（10%~90%，超过 MAX_SPEED_PERCENT=80% 自动压到 80%）
 *
 * 安全：超过 CMD_TIMEOUT_MS（30s）没收到任何指令，自动停车（防断连乱跑）
 */

#ifndef __UART_CMD_H
#define __UART_CMD_H

#ifdef __cplusplus
extern "C" {
#endif

#include "main.h"

void uart_cmd_init(void);
void uart_cmd_poll(void);

#ifdef __cplusplus
}
#endif

#endif /* __UART_CMD_H */
