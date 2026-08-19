---
name: software-publishing
description: 软件发布全流程：软著申请材料自动化、环境检测、打包分发。个人开发者从代码到上架的完整操作指南。
triggers:
  - 软著申请 / 软件著作权
  - 发布软件 / 上架
  - 检查开发环境
  - 打包分发
---

# 软件发布全流程

## 概述

个人开发者发布软件的核心阻力：软著申请材料繁琐。本技能覆盖从代码到上架的完整操作。

## 一、软著申请自动化

### 所需材料
1. 软件著作权登记申请表
2. 软件说明书（用户手册或设计文档）
3. 源代码文档（前30页 + 后30页，每页50行）
4. 身份证明

### 自动化方案

```bash
# 从项目目录一键生成所有申请材料
python D:/Hermes/scripts/soft_copyright_prep.py /path/to/project
```

脚本自动完成：
- 扫描项目结构生成设计说明文档
- 提取源代码前30页和后30页，自动格式化
- 生成申请表草稿
- 输出到 `项目目录/软著材料/` 文件夹

## 二、开发环境检测

检测本机 C/C++/Java/Python 环境是否就绪。详见 `references/env-detection.md`。

快速检测命令：
```bash
python D:/Hermes/scripts/check_dev_env.py
```

## 三、环境安装规范

所有开发工具统一安装到 `D:\sofeware\` 下：
- C/C++: `D:\sofeware\mingw64\` (MinGW-w64)
- Java: `D:\sofeware\java\` (Eclipse Temurin JDK)
- Python: `D:\sofeware\python\`

安装后配环境变量，VS Code 扩展才能识别。

## 四、发布前检查清单

- [ ] 软著材料已生成
- [ ] 代码已去敏感信息（密钥、内网地址）
- [ ] 依赖已锁定（requirements.txt / pom.xml）
- [ ] README 包含安装和运行说明
- [ ] 许可证文件已添加
