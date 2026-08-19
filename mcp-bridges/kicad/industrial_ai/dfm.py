#!/usr/bin/env python3
"""
DFM/DRC 规则检查器 — 数据驱动的制造约束校验

核心理念（借鉴 pcbflow gates.py）:
    规则 = 约束类型 (min/max) + 限值 + 严重级别
    制程能力 = 数据，不是代码 → 改工厂只改 JSON，不动 Python

检查类型:
    - min_track_width: 最小线宽
    - min_clearance: 最小间距（不同网络）
    - copper_to_edge: 铜到板边
    - hole_to_copper: 孔到铜
    - min_via_drill: 最小过孔钻径
    - min_via_pad: 最小过孔焊盘
    - min_annular_ring: 最小环宽 (pad-drill)/2
    - hole_to_hole: 孔到孔
    - bypass_cap_proximity: 去耦电容距 IC 引脚距离 (AI DRC, 借鉴 kicad-ai-assistant)

工厂: JLCPCB / PCBWay, 可扩展
"""

import math
from dataclasses import dataclass, field
from typing import Optional

# ─── 数据结构 ──────────────────────────────────────────

@dataclass
class DfmRule:
    """单条 DFM 规则"""
    name: str
    kind: str              # "min" | "max"
    limit_mm: float
    severity: str = "error"  # "error" | "warning"
    description: str = ""

    def violated(self, value_mm: float) -> bool:
        if self.kind == "min":
            return value_mm < self.limit_mm - 1e-6
        else:
            return value_mm > self.limit_mm + 1e-6

    def verdict(self, value_mm: float) -> dict:
        """返回单条规则的检查结果"""
        is_violation = self.violated(value_mm)
        return {
            "rule": self.name,
            "kind": self.kind,
            "limit_mm": self.limit_mm,
            "actual_mm": round(value_mm, 4),
            "severity": self.severity,
            "pass": not is_violation,
            "detail": f"{'OK' if not is_violation else 'FAIL'}: {self.kind}={self.limit_mm}mm, actual={value_mm:.4f}mm — {self.description}" if self.description else ""
        }


@dataclass
class DfmReport:
    """完整 DFM 报告"""
    fab: str
    total_checks: int = 0
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    passed: list = field(default_factory=list)

    @property
    def pass_all(self) -> bool:
        return len(self.errors) == 0

    def add(self, result: dict):
        self.total_checks += 1
        if result["pass"]:
            self.passed.append(result)
        elif result["severity"] == "error":
            self.errors.append(result)
        else:
            self.warnings.append(result)

    def summary(self) -> dict:
        return {
            "fab": self.fab,
            "total_checks": self.total_checks,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "passed": len(self.passed),
            "all_pass": self.pass_all,
            "error_details": self.errors,
            "warning_details": self.warnings,
        }


# ─── 工厂制程能力 (DATA, not code) ──────────────────────

_FAB_RULES = {
    "JLCPCB": {
        "min_track_width": (0.15, "error", "线宽 ≥ 0.15mm (极限 0.09, 0.15 安全底限)"),
        "min_clearance": (0.15, "error", "间距 ≥ 0.15mm"),
        "copper_to_edge": (0.25, "error", "铜到板边 ≥ 0.25mm"),
        "hole_to_copper": (0.20, "error", "孔到铜 ≥ 0.20mm"),
        "min_via_drill": (0.20, "error", "过孔钻径 ≥ 0.20mm (信号推荐 0.30, 电源 0.40)"),
        "min_via_pad": (0.50, "error", "过孔焊盘 ≥ 0.50mm (信号), 0.60mm (电源)"),
        "min_annular_ring": (0.10, "error", "环宽 ≥ 0.10mm"),
        "min_hole_to_hole": (0.50, "error", "孔到孔 ≥ 0.50mm"),
        "min_silkscreen_width": (0.15, "warning", "丝印线宽 ≥ 0.15mm"),
    },
    "PCBWay": {
        "min_track_width": (0.10, "error", "线宽 ≥ 0.10mm"),
        "min_clearance": (0.10, "error", "间距 ≥ 0.10mm"),
        "copper_to_edge": (0.25, "error", "铜到板边 ≥ 0.25mm"),
        "hole_to_copper": (0.25, "error", "孔到铜 ≥ 0.25mm"),
        "min_via_drill": (0.20, "error", "过孔钻径 ≥ 0.20mm"),
        "min_via_pad": (0.50, "error", "过孔焊盘 ≥ 0.50mm"),
        "min_annular_ring": (0.10, "error", "环宽 ≥ 0.10mm"),
        "min_hole_to_hole": (0.50, "error", "孔到孔 ≥ 0.50mm"),
        "min_silkscreen_width": (0.15, "warning", "丝印线宽 ≥ 0.15mm"),
    },
}


def get_fab_rules(fab: str = "JLCPCB") -> dict:
    """获取指定工厂的 DFM 规则集"""
    return _FAB_RULES.get(fab, _FAB_RULES["JLCPCB"])


def build_rules(fab: str = "JLCPCB") -> list[DfmRule]:
    """构建规则对象列表"""
    rules_data = get_fab_rules(fab)
    rules = []
    for name, (limit, severity, desc) in rules_data.items():
        kind = "min"  # 目前所有规则都是 min 类型
        rules.append(DfmRule(name=name, kind=kind, limit_mm=limit,
                             severity=severity, description=desc))
    return rules


# ─── 具体检查函数 ──────────────────────────────────────

def check_track_width(width_mm: float, fab: str = "JLCPCB") -> dict:
    """检查线宽是否符合工厂制程能力"""
    rules_data = get_fab_rules(fab)
    limit, severity, desc = rules_data["min_track_width"]
    rule = DfmRule("min_track_width", "min", limit, severity, desc)
    return rule.verdict(width_mm)


def check_via(drill_mm: float, pad_mm: float, fab: str = "JLCPCB") -> list[dict]:
    """检查过孔参数"""
    rules_data = get_fab_rules(fab)
    results = []

    # 钻径
    limit, severity, desc = rules_data["min_via_drill"]
    rule = DfmRule("min_via_drill", "min", limit, severity, desc)
    results.append(rule.verdict(drill_mm))

    # 焊盘
    limit, severity, desc = rules_data["min_via_pad"]
    rule = DfmRule("min_via_pad", "min", limit, severity, desc)
    results.append(rule.verdict(pad_mm))

    # 环宽
    annular = (pad_mm - drill_mm) / 2
    limit, severity, desc = rules_data["min_annular_ring"]
    rule = DfmRule("min_annular_ring", "min", limit, severity, desc)
    results.append(rule.verdict(annular))

    return results


def check_bypass_cap_proximity(cap_x: float, cap_y: float,
                                ic_pin_x: float, ic_pin_y: float,
                                max_distance_mm: float = 2.0) -> dict:
    """
    检查去耦电容距 IC 引脚距离（AI DRC 专项检查，借鉴 kicad-ai-assistant）。

    规则: ≤ 2mm OK, 2-4mm 警告, > 4mm 不通过
    理由: 100nF 电容离引脚 5cm 在 100MHz 毫无用处——回路电感占主导。

    Returns:
        {"distance_mm": float, "status": "ok"|"warn"|"fail", "detail": str}
    """
    dx = cap_x - ic_pin_x
    dy = cap_y - ic_pin_y
    distance = math.sqrt(dx * dx + dy * dy)

    if distance <= 2.0:
        status, detail = "ok", f"去耦电容距引脚 {distance:.1f}mm (≤2mm, 优秀)"
    elif distance <= 4.0:
        status, detail = "warn", f"去耦电容距引脚 {distance:.1f}mm (2-4mm, 偏远，高频去耦效果下降)"
    else:
        status, detail = "fail", f"去耦电容距引脚 {distance:.1f}mm (>4mm, 不通过——回路电感过大，高频去耦失效)"

    return {"distance_mm": round(distance, 2), "status": status, "detail": detail}


# ─── AI DRC 批量检查（模拟无 pcbnew 环境）────────────────

def ai_drc_batch(checks: list[dict]) -> DfmReport:
    """
    批量运行 DFM 检查，返回汇总报告。

    输入格式:
    [
        {"check": "track_width", "value_mm": 0.12, "net": "VCC"},
        {"check": "via", "drill_mm": 0.15, "pad_mm": 0.40},
        {"check": "bypass_cap", "cap": "C1", "cap_x": 10, "cap_y": 20,
         "ic_pin": "U1-VDD", "ic_x": 12, "ic_y": 20},
    ]
    """
    report = DfmReport(fab="JLCPCB")

    for i, chk in enumerate(checks):
        check_type = chk.get("check", "")
        label = chk.get("net") or chk.get("via_ref") or chk.get("cap") or f"#{i+1}"

        if check_type == "track_width":
            r = check_track_width(chk["value_mm"])
            r["label"] = label
            report.add(r)

        elif check_type == "via":
            for r in check_via(chk["drill_mm"], chk["pad_mm"]):
                r["label"] = f"{label}"
                report.add(r)

        elif check_type == "bypass_cap":
            r = check_bypass_cap_proximity(
                chk["cap_x"], chk["cap_y"],
                chk["ic_x"], chk["ic_y"]
            )
            r["label"] = f"{label} → {chk.get('ic_pin', 'IC')}"
            # bypass cap 检查不是 pass/fail，而是三态
            if r["status"] == "fail":
                report.errors.append(r)
            elif r["status"] == "warn":
                report.warnings.append(r)
            else:
                report.passed.append(r)
            report.total_checks += 1

        elif check_type == "clearance":
            rules_data = get_fab_rules("JLCPCB")
            limit, severity, desc = rules_data["min_clearance"]
            rule = DfmRule("min_clearance", "min", limit, severity, desc)
            r = rule.verdict(chk["value_mm"])
            r["label"] = label
            report.add(r)

        elif check_type == "copper_to_edge":
            rules_data = get_fab_rules("JLCPCB")
            limit, severity, desc = rules_data["copper_to_edge"]
            rule = DfmRule("copper_to_edge", "min", limit, severity, desc)
            r = rule.verdict(chk["value_mm"])
            r["label"] = label
            report.add(r)

    return report


# ─── 自检 ──────────────────────────────────────────────
if __name__ == "__main__":
    print("DFM 规则检查器 — JLCPCB 制程能力:\n")
    rules = build_rules("JLCPCB")
    for rule in rules:
        print(f"  {rule.name:25s} {rule.kind}={rule.limit_mm}mm [{rule.severity}] — {rule.description}")

    print("\n测试检查:")
    # 通过案例
    r = check_track_width(0.25)
    print(f"  线宽 0.25mm: {'PASS' if r['pass'] else 'FAIL'}")

    # 失败案例
    r = check_track_width(0.10)
    print(f"  线宽 0.10mm: {'PASS' if r['pass'] else 'FAIL'} — {r['detail']}")

    # 去耦电容
    r = check_bypass_cap_proximity(10, 20, 11, 20)
    print(f"  电容距引脚: {r['status']} ({r['distance_mm']}mm)")

    r = check_bypass_cap_proximity(10, 20, 25, 20)
    print(f"  电容距引脚: {r['status']} ({r['distance_mm']}mm)")
