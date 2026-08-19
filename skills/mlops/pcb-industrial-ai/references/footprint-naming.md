# KiCad 封装命名参考

## 规则

KiCad 封装文件名格式：`<封装名>.kicad_mod`

在模板 JSON 的 `footprint` 字段只写封装名（不要扩展名）：
```json
{"footprint": "USB_Micro-B_Molex-105017-0001"}
```

## 分隔符

KiCad 用**横杠 `-`** 不是下划线 `_`：
- ✅ `USB_Micro-B_Molex-105017-0001`
- ❌ `USB_Micro-B_Molex_105017-0001`

## 查找封装

```bash
# 搜封装库目录
ls "D:/sofeware/EDA/share/kicad/footprints/Connector_USB.pretty/" | grep micro

# 搜所有库
ls "D:/sofeware/EDA/share/kicad/footprints/"*/ | grep <关键词>
```

## 已验证的封装名

| 用途 | 库 | 封装名 |
|------|----|--------|
| USB Micro-B | Connector_USB | USB_Micro-B_Molex-105017-0001 |
| USB Micro-B (备选) | Connector_USB | USB_Micro-B_Molex_47346-0001 |
| LQFP-48 MCU | Package_QFP | LQFP-48_7x7mm_P0.5mm |
| TQFP-32 MCU | Package_QFP | TQFP-32_7x7mm_P0.8mm |
| SOT-223 LDO | Package_TO_SOT_SMD | SOT-223-3_TabPin2 |
| SOIC-16W | Package_SO | SOIC-16W_7.5x10.3mm_P1.27mm |
| 0805 电容 | Capacitor_SMD | C_0805_2012Metric |
| 0805 电阻 | Resistor_SMD | R_0805_2012Metric |
| 0805 LED | LED_SMD | LED_0805_2012Metric |
| 轻触开关 | Button_Switch_SMD | SW_Push_1P1T_NO_CK_KMR2 |
| 5032 晶振 | Crystal | Crystal_SMD_5032-2Pin_5.0x3.2mm |
| 排针 1x04 | Connector_PinHeader_2.54mm | PinHeader_1x04_P2.54mm_Vertical |
| 排针 1x06 | Connector_PinHeader_2.54mm | PinHeader_1x06_P2.54mm_Vertical |
| 排针 1x08 | Connector_PinHeader_2.54mm | PinHeader_1x08_P2.54mm_Vertical |
| 排针 1x15 | Connector_PinHeader_2.54mm | PinHeader_1x15_P2.54mm_Vertical |

## 常见失败原因

1. 下划线/横杠混淆 → 搜 `.pretty` 目录确认
2. 封装库名写错 → KiCad 10 必须用完整库名如 `Connector_USB` 不是 `USB`
3. FootprintLoad 返回 None → 封装不存在，用 `ls` 去库里找替代品
