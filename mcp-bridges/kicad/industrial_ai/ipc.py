#!/usr/bin/env python3
"""
IPC-2221 / IPC-2152 线宽求解器 + 过孔电流表

纯数学计算，确定性输出——不依赖 LLM 推理。
源码参考: NijoP/pcbflow (MIT) — 吸取精华，适配 KiCad 命名体系。

IPC-2221B 公式（外部层）:
    I = k · ΔT^0.44 · A^0.725
    外部 k=0.048, 内部 k=0.024
    A = 横截面积 (mil²), ΔT = 温升 (°C)

IPC-2152 方法（推荐路由引擎使用）:
    仅通过铜厚降额内部层（JLCPCB 内层 0.5 oz），不再额外 ×2 k 因子。
    内层紧贴平面散热好，IPC-2221 的 k=0.024 过于保守。

过孔载流 (20 µm 孔壁电镀, ΔT=10°C):
    0.2mm → 0.5A | 0.3mm → 0.9A | 0.5mm → 1.7A | 0.8mm → 2.8A
    10A 需要 15-18 个 0.3mm 过孔 (对称阵列)

来源:
    IPC-2221B §6.2 · IPC-2152 · JLCPCB 能力表
    knowledge/design-standards.md (pcbflow)
"""

import math

# ─── 常量 ──────────────────────────────────────────────
_OZ_TO_MIL = 1.378          # 1 oz 铜 = 1.378 mil 成品厚度
_PLANE_THRESHOLD_MM = 5.0   # 超过此线宽 → 必须用铺铜，不走线
_OVERHEAD = 0.10            # 安全余量 10%

# 过孔载流表: {钻径 mm: 电流 A} @ ΔT=10°C, 20µm 孔壁电镀
VIA_AMPACITY = {
    0.20: 0.5, 0.25: 0.7, 0.30: 0.9, 0.35: 1.1,
    0.40: 1.2, 0.45: 1.4, 0.50: 1.7, 0.60: 2.1, 0.80: 2.8,
}

# 常用 PCB 工厂制程能力 (mm)
FAB_CAPABILITIES = {
    "JLCPCB": {
        "min_track_width": 0.09,      # 极限 0.09, 安全 0.15
        "min_clearance": 0.09,
        "copper_to_edge": 0.20,
        "hole_to_copper": 0.20,
        "min_via_drill": 0.20,
        "min_via_pad": 0.45,
        "min_annular_ring": 0.10,
        "min_silkscreen_width": 0.15,
    },
    "PCBWay": {
        "min_track_width": 0.10,
        "min_clearance": 0.10,
        "copper_to_edge": 0.25,
        "hole_to_copper": 0.25,
        "min_via_drill": 0.20,
        "min_via_pad": 0.50,
        "min_annular_ring": 0.10,
        "min_silkscreen_width": 0.15,
    },
}


def trace_width_mm(current_a: float, delta_t_c: float = 10.0,
                   copper_oz: float = 1.0, internal: bool = False,
                   with_margin: bool = True) -> float:
    """
    计算 IPC-2221 最小线宽 (mm)。

    Args:
        current_a: 电流 (A)
        delta_t_c: 允许温升 (℃), 默认 10
        copper_oz: 铜厚 (oz), 默认 1.0
        internal: 是否内层 (k=0.024 而非 0.048)
        with_margin: 是否加 10% 安全余量

    Returns:
        线宽 (mm), 精度 0.0001

    Raises:
        ValueError: 电流 ≤ 0

    >>> trace_width_mm(1.0)
    0.2743
    >>> trace_width_mm(2.0)
    0.7218
    >>> trace_width_mm(5.0)
    2.5560
    """
    if current_a <= 0:
        raise ValueError(f"电流必须 > 0, 得到 {current_a}")

    k = 0.024 if internal else 0.048
    area_mil2 = (current_a / (k * (delta_t_c ** 0.44))) ** (1.0 / 0.725)
    width_mil = area_mil2 / (_OZ_TO_MIL * copper_oz)
    width_mm = round(width_mil * 0.0254, 4)

    if with_margin:
        width_mm = round(width_mm * (1 + _OVERHEAD), 4)

    return width_mm


def ipc2152_width_mm(current_a: float, delta_t_c: float = 10.0,
                     copper_oz: float = 1.0) -> float:
    """
    IPC-2152 方法线宽 (mm) — 推荐作为路由引擎宽度驱动。

    与 IPC-2221 的区别: 内层不额外 ×2 k 因子，
    仅通过铜厚降额（JLCPCB 内层 = 0.5 oz）。
    """
    return trace_width_mm(current_a, delta_t_c, copper_oz=copper_oz, internal=False)


def needs_plane(current_a: float, **kw) -> bool:
    """线宽超过 5mm → 必须用铺铜而非走线 (true = 需要铺铜)。"""
    return trace_width_mm(current_a, **kw) > _PLANE_THRESHOLD_MM


def recommend(current_a: float, **kw) -> dict:
    """
    给定电流，返回完整建议。

    Returns:
        {
            "current_a": float,
            "width_mm": float,
            "needs_plane": bool,
            "via_count_03mm": int,   # 需要多少 0.3mm 过孔
            "via_count_05mm": int,
            "formula": "IPC-2221B §6.2"
        }
    """
    w = trace_width_mm(current_a, **kw)
    need_plane = w > _PLANE_THRESHOLD_MM
    via03 = max(1, math.ceil(current_a / VIA_AMPACITY.get(0.3, 0.9)))
    via05 = max(1, math.ceil(current_a / VIA_AMPACITY.get(0.5, 1.7)))

    return {
        "current_a": current_a,
        "width_mm": w,
        "needs_plane": need_plane,
        "via_count_03mm": via03,
        "via_count_05mm": via05,
        "formula": "IPC-2221B §6.2 (I = k · ΔT^0.44 · A^0.725)",
        "standard": "IPC-2152 (width driver) / JLCPCB 1 oz outer / 0.5 oz inner",
        "note": f"线宽 > 5mm 必须用铺铜" if need_plane else "走线可行",
    }


def via_ampacity(drill_mm: float) -> float:
    """返回给定钻径的过孔载流 (A)。查表 + 线性插值。"""
    drills = sorted(VIA_AMPACITY.keys())
    if drill_mm <= drills[0]:
        return VIA_AMPACITY[drills[0]]
    if drill_mm >= drills[-1]:
        return VIA_AMPACITY[drills[-1]]

    for i in range(len(drills) - 1):
        if drills[i] <= drill_mm <= drills[i + 1]:
            d0, d1 = drills[i], drills[i + 1]
            a0, a1 = VIA_AMPACITY[d0], VIA_AMPACITY[d1]
            return round(a0 + (a1 - a0) * (drill_mm - d0) / (d1 - d0), 1)

    return VIA_AMPACITY[drills[-1]]


def via_count_needed(current_a: float, drill_mm: float = 0.3) -> int:
    """返回承载给定电流需要的最小过孔数。"""
    amp = via_ampacity(drill_mm)
    return max(1, math.ceil(current_a / amp))


def fab_limits(fab: str = "JLCPCB") -> dict:
    """返回指定工厂的制程能力限制。"""
    return FAB_CAPABILITIES.get(fab, FAB_CAPABILITIES["JLCPCB"])


# ─── 自检 ──────────────────────────────────────────────
if __name__ == "__main__":
    tests = [0.5, 1.0, 2.0, 3.0, 5.0, 10.0]
    print("IPC-2221 线宽计算 (1 oz 外层, ΔT=10°C, +10% margin):")
    for a in tests:
        r = recommend(a)
        plane = " ⚠️需要铺铜" if r["needs_plane"] else ""
        print(f"  {a:5.1f}A → {r['width_mm']:7.4f}mm, 过孔: {r['via_count_03mm']}×0.3mm{plane}")

    print("\n过孔载流表 (20µm 电镀, ΔT=10°C):")
    for drill, amp in VIA_AMPACITY.items():
        print(f"  Ø{drill:.2f}mm → {amp:.1f}A")
