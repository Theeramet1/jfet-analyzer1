"""DC self-bias Q-point solver and operating-region checker for N-channel JFET."""

import math

from src.validation import validate_circuit_params, validate_device_params


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> dict[str, float | bool | str | list[float] | None]:
    """Solve for the DC self-bias Q-point and verify the saturation-region condition.

    Units contract: currents in mA, resistances in kΩ, voltages in V (mA * kΩ = V).

    Inputs:
        vdd_v: Drain supply voltage VDD in V (> 0).
        rd_kohm: Drain resistor RD in kΩ (>= 0).
        rs_kohm: Source resistor RS in kΩ (> 0).
        idss_ma: Saturation drain current IDSS in mA (> 0).
        vp_v: Pinch-off voltage VP = VGS(off) in V (< 0).

    Returns:
        Structured dict with Q-point values (idq_ma, vgsq_v, vdsq_v, vd_v, vs_v,
        vds_sat_min_v), candidate quadratic roots, is_saturation flag, status,
        and warning message (None when valid).
    """
    validate_device_params(idss_ma, vp_v)
    validate_circuit_params(vdd_v, rd_kohm, rs_kohm)

    # Substitute VGS = -ID * RS into Shockley's equation:
    # ID = IDSS * (1 + k * ID)^2, where k = RS / VP (< 0)
    k = rs_kohm / vp_v
    a = idss_ma * (k ** 2)
    b = 2.0 * idss_ma * k - 1.0
    c = idss_ma

    discriminant = b ** 2 - 4.0 * a * c
    if discriminant < 0.0:
        raise ValueError("Error: No real solution found for self-bias equation")

    sqrt_disc = math.sqrt(discriminant)
    root_low = (-b - sqrt_disc) / (2.0 * a)
    root_high = (-b + sqrt_disc) / (2.0 * a)
    candidates = [root_low, root_high]

    # Select the unique physical root satisfying VP <= VGS <= 0 (i.e., 0 <= ID <= IDSS).
    eps = 1e-9
    physical_roots = [
        id_cand
        for id_cand in candidates
        if (vp_v - eps) <= (-id_cand * rs_kohm) <= eps
    ]
    if len(physical_roots) != 1:
        raise ValueError(
            "Error: Could not isolate a unique physical root in VP <= VGS <= 0"
        )

    idq_ma = max(0.0, min(idss_ma, physical_roots[0]))
    vs_v = idq_ma * rs_kohm
    vgsq_v = -vs_v
    vd_v = vdd_v - idq_ma * rd_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    vds_sat_min_v = vgsq_v - vp_v

    is_saturation = vdsq_v >= (vds_sat_min_v - 1e-12)
    if is_saturation:
        status = "Saturation (Valid)"
        warning = None
    else:
        status = "WARNING: Model not applicable"
        warning = (
            f"WARNING: Model not applicable — circuit is outside saturation "
            f"(VDSQ = {vdsq_v:.4f} V < VGSQ - VP = {vds_sat_min_v:.4f} V). "
            "Shockley Q-point cannot be treated as valid."
        )

    return {
        "idq_ma": idq_ma,
        "vgsq_v": vgsq_v,
        "vdsq_v": vdsq_v,
        "vd_v": vd_v,
        "vs_v": vs_v,
        "vds_sat_min_v": vds_sat_min_v,
        "candidate_roots_ma": candidates,
        "is_saturation": is_saturation,
        "status": status,
        "warning": warning,
    }
