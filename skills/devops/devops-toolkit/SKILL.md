---
name: devops-toolkit
description: DevOps工具包v4.2：CI/CD+API+Shell+监控+压测+事故+部署+备份+邮件
---

# DevOps Toolkit v4.2

## 9子方向

```
CI/CD(GitHub Actions) · API设计(RESTful) · Shell脚本(严格模式)
· 监控(Prometheus/Grafana) · 压测(k6/Locust) · 事故响应(postmortem/5Whys)
· 零停机部署(蓝绿/金丝雀) · 备份(3-2-1原则) · 邮件(SPF/DKIM)
```

## 部署流水线

```
push → CI(lint+test) → build → deploy(staging) → 
verify → deploy(production/canary) → monitor
```

## 闭环联动

```
事故 → incident-response → feedback-loop → 改进
监控告警 → agent-operations → 自动处理
部署失败 → auto-rollback → postmortem
```
