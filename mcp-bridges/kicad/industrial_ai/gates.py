#!/usr/bin/env python3
"""
硬门控系统 — 借鉴 pcbflow gates.py 的设计理念

每个检查阶段对应一个门 (gate)，门内跑真实检查，不给臆测结论。
出口（Gerber 生成）硬性阻断：所有门必须 PASS 且有人工审批记录。

门控状态层级（最严重优先）:
    BLOCKED → 无法运行检查（工具/环境问题）
    EMPTY   → 检查对象缺失（没东西可判）
    FAIL    → 有真实违规（error 级别）
    WARN    → 只有警告，无错误
    PASS    → 全部通过

关键设计:
    - export 永远不签 DRC，永远不下单
    - 每个门的判断是 "计算" 出来的，不是文字描述的
    - 硬阻断: 任一 FAIL → 不出 Gerber
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:
    from . import dfm
    from . import ipc
except ImportError:
    import dfm
    import ipc

# 优先级（高→低）
_PRECEDENCE = ("BLOCKED", "EMPTY", "FAIL", "WARN", "PASS")


@dataclass
class GateOutcome:
    """单门检查结果"""
    name: str
    status: str              # BLOCKED | EMPTY | FAIL | WARN | PASS
    summary: str
    details: list = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    @property
    def blocked(self) -> bool:
        return self.status == "BLOCKED"

    @property
    def failed(self) -> bool:
        return self.status == "FAIL"


@dataclass
class GateSuite:
    """全部门控结果集合"""
    gates: list = field(default_factory=list)
    approval: bool = False   # 人工审批标记

    @property
    def all_pass(self) -> bool:
        return all(g.status == "PASS" for g in self.gates)

    @property
    def can_export(self) -> bool:
        """能否导出 Gerber？需要全部门 PASS + 人工审批"""
        return self.all_pass and self.approval

    def summary(self) -> dict:
        """汇总输出"""
        overall = combine([g for g in self.gates])
        return {
            "overall_status": overall,
            "can_export": self.can_export,
            "needs_approval": not self.approval,
            "gates": [
                {
                    "name": g.name,
                    "status": g.status,
                    "summary": g.summary,
                    "details": g.details,
                }
                for g in self.gates
            ],
            "blocker": None if self.can_export else self._first_blocker(),
        }

    def _first_blocker(self) -> Optional[str]:
        """返回第一个阻塞原因"""
        if not self.approval and self.all_pass:
            return "等待人工审批 (approve=true)"
        for g in self.gates:
            if g.failed:
                return f"门 [{g.name}] 不通过: {g.summary}"
            if g.blocked:
                return f"门 [{g.name}] 无法执行: {g.summary}"
        return None


def combine(gates: list[GateOutcome]) -> str:
    """合并多个门的结果，取最严重的状态"""
    present = {g.status for g in gates}
    for s in _PRECEDENCE:
        if s in present:
            return s
    return "EMPTY"


def gate_schematic_audit(errors: int, warnings: int) -> GateOutcome:
    """
    原理图审查门 — 检查 ERC 结果

    Args:
        errors: ERC 错误数
        warnings: ERC 警告数
    """
    if errors > 0:
        return GateOutcome(
            name="schematic_audit",
            status="FAIL",
            summary=f"ERC {errors} error(s), {warnings} warning(s)",
            details=[
                f"ERC 发现 {errors} 个错误，必须修复后才能进入布局阶段",
                f"建议: 运行原理图 ERC 检查并逐个解决",
            ]
        )
    elif warnings > 0:
        return GateOutcome(
            name="schematic_audit",
            status="WARN",
            summary=f"ERC clean ({warnings} warning(s))",
            details=[f"ERC 通过但有 {warnings} 个警告，建议检查"]
        )
    else:
        return GateOutcome(
            name="schematic_audit",
            status="PASS",
            summary="ERC clean — 0 errors, 0 warnings"
        )


def gate_drc_check(drc_errors: int, drc_warnings: int) -> GateOutcome:
    """
    DRC 审查门 — 检查 PCB DRC 结果
    借鉴 pcbflow: DRC=0 是硬性要求，不是建议
    """
    if drc_errors > 0:
        return GateOutcome(
            name="drc_check",
            status="FAIL",
            summary=f"DRC {drc_errors} error(s) — 必须清零才能出 Gerber",
            details=[
                f"DRC 发现 {drc_errors} 个错误",
                "这是硬性阻断：DRC 不通过，绝对不能出制造文件",
                "建议: 运行 DRC 检查 → 逐个定位违规 → 修复 → 重新 DRC"
            ]
        )
    elif drc_warnings > 0:
        return GateOutcome(
            name="drc_check",
            status="WARN",
            summary=f"DRC clean ({drc_warnings} warning(s))",
            details=[f"{drc_warnings} 个警告，建议检查但非阻断"]
        )
    else:
        return GateOutcome(
            name="drc_check",
            status="PASS",
            summary="DRC clean — 0 errors, 0 warnings"
        )


def gate_dfm_check(dfm_report: dfm.DfmReport) -> GateOutcome:
    """
    DFM 制造可行性门 — 检查是否符合工厂制程能力
    """
    s = dfm_report.summary()
    if s["errors"] > 0:
        return GateOutcome(
            name="dfm_check",
            status="FAIL",
            summary=f"DFM {s['errors']} error(s) — 不符合 {s['fab']} 制程能力",
            details=[
                f"{s['fab']} 制程限制违规: {s['errors']} 项",
                *[f"  - [{e['severity']}] {e['label']}: {e['detail']}" for e in s["error_details"]]
            ]
        )
    elif s["warnings"] > 0:
        return GateOutcome(
            name="dfm_check",
            status="WARN",
            summary=f"DFM clean ({s['warnings']} warning(s))",
            details=[f"建议检查的项: {s['warnings']}"]
        )
    else:
        return GateOutcome(
            name="dfm_check",
            status="PASS",
            summary=f"DFM pass — 符合 {s['fab']} 制程能力"
        )


def gate_ipc_width_check(traces: list[dict]) -> GateOutcome:
    """
    IPC 线宽检查门 — 检查走线宽度是否满足载流要求

    Args:
        traces: [{"net": "VCC", "current_a": 2.0, "width_mm": 0.25, "layer": "F.Cu"}, ...]
    """
    violations = []
    warnings = []

    for t in traces:
        net = t.get("net", "?")
        current = t.get("current_a", 0)
        actual_width = t.get("width_mm", 0)
        layer = t.get("layer", "F.Cu")
        internal = layer.startswith("B") or layer.startswith("In")

        if current <= 0:
            continue

        required = ipc.trace_width_mm(current, internal=internal)

        if actual_width < required:
            violations.append(
                f"  [{net}] 电流={current}A, 需要 ≥{required:.3f}mm, 实际={actual_width:.3f}mm (差 {required-actual_width:.3f}mm)"
            )
        elif actual_width < required * 1.1:
            warnings.append(
                f"  [{net}] 电流={current}A, 需要 ≥{required:.3f}mm, 实际={actual_width:.3f}mm (余量不足10%)"
            )

    if violations:
        return GateOutcome(
            name="ipc_width_check",
            status="FAIL",
            summary=f"{len(violations)} 条走线不满足 IPC-2221 载流要求",
            details=violations
        )
    elif warnings:
        return GateOutcome(
            name="ipc_width_check",
            status="WARN",
            summary=f"{len(warnings)} 条走线载流余量不足 10%",
            details=warnings
        )
    else:
        return GateOutcome(
            name="ipc_width_check",
            status="PASS",
            summary=f"IPC-2221 载流检查通过 ({len(traces)} 条走线)"
        )


def gate_bypass_cap_check(caps: list[dict]) -> GateOutcome:
    """
    去耦电容检查门 — 借鉴 kicad-ai-assistant 的 AI DRC 思路

    Args:
        caps: [{"cap_ref": "C1", "cap_x": 10, "cap_y": 20,
                "ic_pin": "U1-VDD", "ic_x": 12, "ic_y": 20}, ...]
    """
    violations = []
    far_warnings = []

    for c in caps:
        r = dfm.check_bypass_cap_proximity(
            c["cap_x"], c["cap_y"], c["ic_x"], c["ic_y"]
        )
        label = f"{c.get('cap_ref','?')} → {c.get('ic_pin','?')}"
        if r["status"] == "fail":
            violations.append(f"  [{label}] {r['detail']}")
        elif r["status"] == "warn":
            far_warnings.append(f"  [{label}] {r['detail']}")

    if violations:
        return GateOutcome(
            name="bypass_cap_check",
            status="FAIL",
            summary=f"{len(violations)} 颗去耦电容距 IC 引脚 > 4mm",
            details=violations
        )
    elif far_warnings:
        return GateOutcome(
            name="bypass_cap_check",
            status="WARN",
            summary=f"{len(far_warnings)} 颗去耦电容距 IC 引脚 2-4mm (偏远)",
            details=far_warnings
        )
    else:
        return GateOutcome(
            name="bypass_cap_check",
            status="PASS",
            summary="所有去耦电容 ≤ 2mm 距 IC 引脚"
        )


# ─── 全流程门控套件 ────────────────────────────────────

def full_gate_check(schematic_erc: dict = None,
                    pcb_drc: dict = None,
                    dfm_report: dfm.DfmReport = None,
                    traces: list = None,
                    caps: list = None,
                    approval: bool = False) -> GateSuite:
    """
    运行全部门控检查。

    Args:
        schematic_erc: {"errors": int, "warnings": int}
        pcb_drc: {"errors": int, "warnings": int}
        dfm_report: DFM 检查报告
        traces: 走线列表
        caps: 去耦电容列表
        approval: 是否已人工审批
    """
    suite = GateSuite(approval=approval)

    if schematic_erc is not None:
        suite.gates.append(gate_schematic_audit(
            schematic_erc.get("errors", 0),
            schematic_erc.get("warnings", 0)
        ))

    if pcb_drc is not None:
        suite.gates.append(gate_drc_check(
            pcb_drc.get("errors", 0),
            pcb_drc.get("warnings", 0)
        ))

    if dfm_report is not None:
        suite.gates.append(gate_dfm_check(dfm_report))

    if traces is not None and len(traces) > 0:
        suite.gates.append(gate_ipc_width_check(traces))

    if caps is not None and len(caps) > 0:
        suite.gates.append(gate_bypass_cap_check(caps))

    return suite


# ─── 自检 ──────────────────────────────────────────────
if __name__ == "__main__":
    # 模拟全流程检查
    suite = full_gate_check(
        schematic_erc={"errors": 0, "warnings": 0},
        pcb_drc={"errors": 0, "warnings": 1},
        traces=[
            {"net": "VCC_5V", "current_a": 0.5, "width_mm": 0.25, "layer": "F.Cu"},
            {"net": "VCC_3V3", "current_a": 0.3, "width_mm": 0.25, "layer": "F.Cu"},
            {"net": "MOTOR_PWR", "current_a": 3.0, "width_mm": 0.50, "layer": "F.Cu"},
        ],
        caps=[
            {"cap_ref": "C1", "cap_x": 0, "cap_y": 0, "ic_pin": "U1-VDD", "ic_x": 1, "ic_y": 0},
        ],
        approval=False,
    )

    s = suite.summary()
    print(f"整体状态: {s['overall_status']}")
    print(f"可导出: {s['can_export']}")
    if s['blocker']:
        print(f"阻塞原因: {s['blocker']}")
    for g in s['gates']:
        status_icon = "✅" if g['status'] == 'PASS' else ("⚠️" if g['status'] == 'WARN' else "❌")
        print(f"  {status_icon} {g['name']}: {g['summary']}")
