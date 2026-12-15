"""Shockley transfer characteristic model for an N-channel JFET."""

from src.validation import validate_device_params, validate_vgs


def compute_transfer_id(idss_ma: float, vp_v: float, vgs_v: float) -> dict[str, float | str]:
    """Compute drain current ID (mA) at VGS (V) using Shockley's model with cutoff check.

    Inputs:
        idss_ma: Saturation drain current IDSS in mA (> 0).
        vp_v: Pinch-off voltage VP = VGS(off) in V (< 0).
        vgs_v: Gate-source voltage VGS in V (<= 0; values <= VP yield cutoff).

    Returns:
        Dict with keys 'vgs_v' (float), 'id_ma' (float), and 'status' (str).
    """
    validate_device_params(idss_ma, vp_v)
    validate_vgs(vgs_v)

    if vgs_v <= vp_v:
        return {"vgs_v": vgs_v, "id_ma": 0.0, "status": "Cutoff"}

    id_ma = idss_ma * (1.0 - vgs_v / vp_v) ** 2
    return {"vgs_v": vgs_v, "id_ma": id_ma, "status": "Active / Shockley"}


def generate_transfer_curve(
    idss_ma: float,
    vp_v: float,
    num_points: int = 101,
) -> tuple[list[float], list[float]]:
    """Generate (VGS, ID) curve samples across [VP, 0 V] using a loop.

    Inputs:
        idss_ma: Saturation drain current IDSS in mA (> 0).
        vp_v: Pinch-off voltage VP in V (< 0).
        num_points: Number of sample points (>= 2).

    Returns:
        Tuple (vgs_values_v, id_values_ma) ordered from VP to 0 V.
    """
    validate_device_params(idss_ma, vp_v)
    if num_points < 2:
        raise ValueError("Error: num_points must be >= 2")

    vgs_values: list[float] = []
    id_values: list[float] = []
    step = (0.0 - vp_v) / (num_points - 1)

    for idx in range(num_points):
        vgs_v = 0.0 if idx == num_points - 1 else vp_v + idx * step
        result = compute_transfer_id(idss_ma, vp_v, vgs_v)
        vgs_values.append(float(result["vgs_v"]))
        id_values.append(float(result["id_ma"]))

    return vgs_values, id_values
