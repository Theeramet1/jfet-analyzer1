"""Matplotlib plotting helpers for JFET transfer curves and self-bias Q-points."""

from pathlib import Path
import sys
from typing import Any

import matplotlib

if not sys.stdin.isatty():
    matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _plot_shockley_base(
    ax: plt.Axes,
    vgs_values: list[float],
    id_values: list[float],
    idss_ma: float,
    vp_v: float,
    title: str,
) -> None:
    """Draw shared Shockley curve, endpoints, axes with units, and grid."""
    ax.plot(
        vgs_values,
        id_values,
        color="#07766e",
        linewidth=2.4,
        label=f"Shockley Curve (IDSS={idss_ma:.2f} mA, VP={vp_v:.2f} V)",
    )
    ax.scatter([vp_v, 0.0], [0.0, idss_ma], color="#103658", zorder=4, s=36)
    ax.set_title(title)
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.axhline(0.0, color="#64748b", linewidth=0.9)
    ax.axvline(0.0, color="#64748b", linewidth=0.9)


def _save_figure(fig: plt.Figure, ax: plt.Axes, output_path: str | Path) -> Path:
    """Finalize legend, layout, save PNG, display interactively if TTY, and close."""
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    ax.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(dest)
    if sys.stdin.isatty():
        plt.show()
    plt.close(fig)
    return dest


def plot_transfer_curve(
    vgs_values: list[float],
    id_values: list[float],
    idss_ma: float,
    vp_v: float,
    output_path: str | Path = Path("outputs/transfer_curve.png"),
    highlight_point: dict[str, float | str] | None = None,
) -> Path:
    """Plot ID (mA) vs VGS (V) and save the figure as a PNG file."""
    fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=150)
    _plot_shockley_base(
        ax,
        vgs_values,
        id_values,
        idss_ma,
        vp_v,
        "N-Channel JFET Transfer Characteristic",
    )

    if highlight_point is not None:
        pt_vgs = float(highlight_point["vgs_v"])
        pt_id = float(highlight_point["id_ma"])
        pt_status = str(highlight_point["status"])
        ax.scatter(
            [pt_vgs],
            [pt_id],
            color="#a65a2c",
            zorder=5,
            s=65,
            label=f"Check Point ({pt_vgs:.2f} V, {pt_id:.2f} mA) [{pt_status}]",
        )

    return _save_figure(fig, ax, output_path)


def plot_self_bias_qpoint(
    vgs_values: list[float],
    id_values: list[float],
    idss_ma: float,
    vp_v: float,
    rs_kohm: float,
    qpoint: dict[str, Any],
    output_path: str | Path = Path("outputs/self_bias_qpoint.png"),
) -> Path:
    """Plot Transfer Curve, Self-Bias Load Line, and Q-point or saturation warning."""
    fig, ax = plt.subplots(figsize=(7.8, 5.0), dpi=150)
    _plot_shockley_base(
        ax,
        vgs_values,
        id_values,
        idss_ma,
        vp_v,
        "N-Channel JFET Self-Bias Analysis",
    )

    # Self-bias load line: VGS = -ID * RS  =>  ID = -VGS / RS (clip to readable y-range)
    vgs_line_min = max(vp_v, -1.05 * idss_ma * rs_kohm)
    load_vgs = [vgs_line_min, 0.0]
    load_id = [-vgs_line_min / rs_kohm, 0.0]
    ax.plot(
        load_vgs,
        load_id,
        color="#2563eb",
        linestyle="--",
        linewidth=2.0,
        label=f"Self-Bias Load Line (RS={rs_kohm:.2f} kΩ)",
    )

    vgsq = float(qpoint["vgsq_v"])
    idq = float(qpoint["idq_ma"])
    vdsq = float(qpoint["vdsq_v"])
    is_sat = bool(qpoint["is_saturation"])

    ax.plot([vgsq, vgsq], [0.0, idq], color="#94a3b8", linestyle=":", linewidth=1.2)
    ax.plot([vp_v, vgsq], [idq, idq], color="#94a3b8", linestyle=":", linewidth=1.2)

    if is_sat:
        ax.scatter(
            [vgsq],
            [idq],
            color="#a65a2c",
            zorder=6,
            s=80,
            label=f"Q-point ({vgsq:.2f} V, {idq:.2f} mA, VDS={vdsq:.2f} V) [Saturation]",
        )
        ax.annotate(
            f"Q ({vgsq:.2f} V, {idq:.2f} mA)",
            xy=(vgsq, idq),
            xytext=(10, -14),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold",
            color="#815025",
        )
    else:
        ax.scatter(
            [vgsq],
            [idq],
            color="#dc2626",
            marker="X",
            zorder=6,
            s=110,
            label=f"WARNING: Model Invalid ({vgsq:.2f} V, {idq:.2f} mA, VDS={vdsq:.2f} V)",
        )
        ax.text(
            0.98,
            0.06,
            "WARNING: Model not applicable\n(Outside Saturation: VDS < VGS - VP)",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#991b1b",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#fee2e2", "edgecolor": "#dc2626"},
        )

    ax.set_ylim(-0.05 * idss_ma, 1.15 * idss_ma)
    return _save_figure(fig, ax, output_path)
