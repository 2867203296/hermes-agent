---
name: software-licensing
description: 软件许可：MIT/GPL/Apache/AGPL区别、开源选型、商业保护.
triggers:
  - 许可证 / License
  - MIT / GPL / Apache
  - 开源协议
  - 商业保护
---

# 软件许可

## 常见开源协议

```
MIT：最宽松
  → 随便用、改、卖，只需保留版权声明
  → 适合：想最大程度推广的项目

Apache 2.0：宽松+专利保护
  → 类似 MIT，但明确授予专利权
  → 适合：有专利风险的项目

GPL v3：强制开源
  → 用了你的代码，他的代码也必须开源
  → 适合：想保证代码永远开源

AGPL v3：网络版 GPL
  → 就算不"发布"只"提供服务"，也要开源
  → 适合：SaaS 防闭源

LGPL：弱 GPL
  → 库本身修改要开源，但调用方不需要
  → 适合：希望商业公司用的库
```

## 选型指南

```
想最大程度传播 → MIT
想保护专利 → Apache 2.0
想强制开源 → GPL v3
想防云厂商白嫖 → AGPL v3
商用代码 → 不开源（专有许可）
```

## 双重许可

```
开源版：GPL（免费，但商用受限）
商业版：付费获得 MIT 许可（想闭源就付钱）

例子：Qt、MySQL 都是这个模式
你的 KiCad Bridge 也可以这样！
```

## LICENSE 文件

```text
MIT License

Copyright (c) 2026 郑鑫

Permission is hereby granted, free of charge...
# 标准模板，GitHub 创建仓库时直接选
```

## 保护你的代码

```
1. 核心技术：不开源（保持竞争优势）
2. 周边工具：MIT 开源（吸引用户）
3. 增值服务：付费（企业定制/培训）

你的策略：
核心 AI Agent 能力 → Hermes 技能（不开源）
KiCad Bridge → MIT（吸引电子工程师）
企业定制 → 付费咨询
```
