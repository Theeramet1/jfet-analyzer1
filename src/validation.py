"""Input parsing and physical-boundary validation for N-channel JFET analysis."""

import math


def parse_finite_float(raw_value: str, label: str) -> float:
    """Parse a string into a finite float; raise ValueError for non-numeric or NaN/inf."""
    text = raw_value.strip()
    if not text:
        raise ValueError(f"Error: {label} cannot be empty")
    try:
        value = float(text)
    except ValueError as exc:
        raise ValueError(f"Error: {label} must be a valid number") from exc
    if not math.isfinite(value):
        raise ValueError(f"Error: {label} must be a finite number")
    return value


def validate_device_params(idss_ma: float, vp_v: float) -> tuple[float, float]:
    """Validate N-channel JFET parameters: IDSS > 0 mA and VP < 0 V."""
    if idss_ma <= 0.0:
        raise ValueError("Error: IDSS must be > 0 mA")
    if vp_v >= 0.0:
        raise ValueError("Error: VP must be < 0 V for N-channel JFET")
    return idss_ma, vp_v


def validate_vgs(vgs_v: float) -> float:
    """Validate gate-source voltage for the Lab 5 DC scope (VGS <= 0 V)."""
    if vgs_v > 0.0:
        raise ValueError("Error: VGS > 0 V is outside Lab 5 scope")
    return vgs_v


def validate_circuit_params(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
) -> tuple[float, float, float]:
    """Validate self-bias DC circuit parameters: VDD > 0 V, RD >= 0 kΩ, RS > 0 kΩ."""
    if vdd_v <= 0.0:
        raise ValueError("Error: VDD must be > 0 V")
    if rd_kohm < 0.0:
        raise ValueError("Error: RD must be >= 0 kΩ")
    if rs_kohm <= 0.0:
        raise ValueError("Error: RS must be > 0 kΩ for self-bias")
    return vdd_v, rd_kohm, rs_kohm
