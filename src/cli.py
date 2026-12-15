"""Interactive CLI for the N-channel JFET analyzer."""

from pathlib import Path

from src.jfet_model import compute_transfer_id, generate_transfer_curve
from src.plotter import plot_self_bias_qpoint, plot_transfer_curve
from src.self_bias import solve_self_bias
from src.validation import (
    parse_finite_float,
    validate_circuit_params,
    validate_device_params,
)
from src.web_server import serve_web_app


def _prompt_float(prompt_text: str, label: str) -> float:
    """Read one line from stdin and parse it as a finite float."""
    return parse_finite_float(input(prompt_text), label)


def _prompt_optional_float(prompt_text: str, label: str) -> float | None:
    """Read one line from stdin; return None if blank, else parse as a finite float."""
    raw = input(prompt_text).strip()
    if not raw:
        return None
    return parse_finite_float(raw, label)


def run_transfer_mode() -> int:
    """Run Mode 1 (Transfer Characteristic Curve & optional single-point ID(VGS))."""
    print("\n--- Mode 1: Transfer Characteristic (Shockley Model) ---")
    try:
        idss_ma = _prompt_float("Enter IDSS (mA, > 0): ", "IDSS")
        vp_v = _prompt_float("Enter VP (V, < 0): ", "VP")
        validate_device_params(idss_ma, vp_v)

        vgs_check = _prompt_optional_float(
            "Enter VGS (V, <= 0) for single-point check [Enter to skip]: ",
            "VGS",
        )

        point_result = None
        if vgs_check is not None:
            point_result = compute_transfer_id(idss_ma, vp_v, vgs_check)

        vgs_curve, id_curve = generate_transfer_curve(idss_ma, vp_v, num_points=101)
        plot_path = plot_transfer_curve(
            vgs_curve,
            id_curve,
            idss_ma,
            vp_v,
            output_path=Path("outputs/transfer_curve.png"),
            highlight_point=point_result,
        )
    except ValueError as err:
        print(f"\n{err}")
        return 1

    print("\nSample Transfer Curve Points (VP to 0 V):")
    print(f"{'VGS (V)':>12} | {'ID (mA)':>12}")
    print("-" * 27)
    for idx in range(0, len(vgs_curve), 25):
        print(f"{vgs_curve[idx]:12.3f} | {id_curve[idx]:12.3f}")

    if point_result is not None:
        print("\nSingle-Point Evaluation:")
        print(f"  VGS    = {float(point_result['vgs_v']):.4f} V")
        print(f"  ID     = {float(point_result['id_ma']):.4f} mA")
        print(f"  Status = {point_result['status']}")

    print(f"\nSaved transfer curve plot to: {plot_path}")
    return 0


def run_self_bias_mode() -> int:
    """Run Mode 2 (DC Self-Bias Q-Point Solver & Operating-Region Check)."""
    print("\n--- Mode 2: Self-Bias Q-Point Analysis ---")
    try:
        idss_ma = _prompt_float("Enter IDSS (mA, > 0): ", "IDSS")
        vp_v = _prompt_float("Enter VP (V, < 0): ", "VP")
        validate_device_params(idss_ma, vp_v)

        vdd_v = _prompt_float("Enter VDD (V, > 0): ", "VDD")
        rd_kohm = _prompt_float("Enter RD (kΩ, >= 0): ", "RD")
        rs_kohm = _prompt_float("Enter RS (kΩ, > 0): ", "RS")
        validate_circuit_params(vdd_v, rd_kohm, rs_kohm)

        qpoint = solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)
        vgs_curve, id_curve = generate_transfer_curve(idss_ma, vp_v, num_points=101)
        plot_path = plot_self_bias_qpoint(
            vgs_curve,
            id_curve,
            idss_ma,
            vp_v,
            rs_kohm,
            qpoint,
            output_path=Path("outputs/self_bias_qpoint.png"),
        )
    except ValueError as err:
        print(f"\n{err}")
        return 1

    roots = qpoint["candidate_roots_ma"]
    print("\nQuadratic Candidate Roots (ID):")
    for idx, cand in enumerate(roots, start=1):
        cand_vgs = -cand * rs_kohm
        mark = "SELECTED (VP <= VGS <= 0)" if vp_v - 1e-9 <= cand_vgs <= 1e-9 else "REJECTED (outside [VP, 0])"
        print(f"  Root {idx}: ID = {cand:.4f} mA, VGS = {cand_vgs:.4f} V -> {mark}")

    print("\nSelf-Bias Operating Point (Units: mA, kΩ, V):")
    print(f"  IDQ          = {float(qpoint['idq_ma']):.4f} mA")
    print(f"  VGSQ         = {float(qpoint['vgsq_v']):.4f} V")
    print(f"  VS           = {float(qpoint['vs_v']):.4f} V")
    print(f"  VD           = {float(qpoint['vd_v']):.4f} V")
    print(f"  VDSQ         = {float(qpoint['vdsq_v']):.4f} V")
    print(f"  VGSQ - VP    = {float(qpoint['vds_sat_min_v']):.4f} V")
    print(f"  Status       = {qpoint['status']}")

    if qpoint["warning"] is not None:
        print(f"\n{qpoint['warning']}")

    print(f"\nSaved self-bias plot to: {plot_path}")
    return 0


def main() -> int:
    """Display the interactive menu and dispatch to the selected analysis mode."""
    print("=== N-Channel JFET Analyzer (jfet-analyzer) ===")
    print("1) Transfer Curve & Single-point ID(VGS)")
    print("2) Self-Bias Q-Point Analysis")
    print("3) Launch Web UI (http://127.0.0.1:8000)")
    choice = input("Select mode [1/2/3]: ").strip()

    if choice == "1":
        return run_transfer_mode()
    if choice == "2":
        return run_self_bias_mode()
    if choice == "3":
        serve_web_app(host="127.0.0.1", port=8000)
        return 0

    print("\nError: Invalid menu selection. Please choose 1, 2, or 3.")
    return 1
