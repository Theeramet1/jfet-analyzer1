"""Lightweight HTTP server exposing the JFET Web UI and JSON analysis APIs."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Any

from src.jfet_model import compute_transfer_id, generate_transfer_curve
from src.self_bias import solve_self_bias
from src.validation import (
    parse_finite_float,
    validate_circuit_params,
    validate_device_params,
)

WEB_INDEX_PATH = Path(__file__).resolve().parent.parent / "web" / "index.html"


def _parse_number_field(payload: dict[str, Any], key: str, label: str) -> float:
    """Extract and validate a finite float field from a JSON payload."""
    if key not in payload or payload[key] is None:
        raise ValueError(f"Error: {label} is required")
    return parse_finite_float(str(payload[key]), label)


def handle_transfer_request(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute Shockley transfer curve and optional single-point evaluation."""
    idss_ma = _parse_number_field(payload, "idss_ma", "IDSS")
    vp_v = _parse_number_field(payload, "vp_v", "VP")
    validate_device_params(idss_ma, vp_v)

    raw_vgs = payload.get("vgs_v")
    point_result = None
    if raw_vgs is not None and str(raw_vgs).strip() != "":
        vgs_v = parse_finite_float(str(raw_vgs), "VGS")
        point_result = compute_transfer_id(idss_ma, vp_v, vgs_v)

    vgs_curve, id_curve = generate_transfer_curve(idss_ma, vp_v, num_points=101)
    sample_points = [
        {"vgs_v": vgs_curve[idx], "id_ma": id_curve[idx]}
        for idx in range(0, len(vgs_curve), 25)
    ]

    return {
        "ok": True,
        "idss_ma": idss_ma,
        "vp_v": vp_v,
        "curve": {"vgs_v": vgs_curve, "id_ma": id_curve},
        "sample_points": sample_points,
        "point": point_result,
    }


def handle_self_bias_request(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute DC self-bias Q-point, roots, saturation status, and transfer curve."""
    idss_ma = _parse_number_field(payload, "idss_ma", "IDSS")
    vp_v = _parse_number_field(payload, "vp_v", "VP")
    vdd_v = _parse_number_field(payload, "vdd_v", "VDD")
    rd_kohm = _parse_number_field(payload, "rd_kohm", "RD")
    rs_kohm = _parse_number_field(payload, "rs_kohm", "RS")

    validate_device_params(idss_ma, vp_v)
    validate_circuit_params(vdd_v, rd_kohm, rs_kohm)

    qpoint = solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)
    vgs_curve, id_curve = generate_transfer_curve(idss_ma, vp_v, num_points=101)

    return {
        "ok": True,
        "idss_ma": idss_ma,
        "vp_v": vp_v,
        "vdd_v": vdd_v,
        "rd_kohm": rd_kohm,
        "rs_kohm": rs_kohm,
        "curve": {"vgs_v": vgs_curve, "id_ma": id_curve},
        "qpoint": qpoint,
    }


class JfetRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the static UI and JSON calculation endpoints."""

    def _send_json(self, status_code: int, body: dict[str, Any]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Error: Invalid JSON request body") from exc
        if not isinstance(data, dict):
            raise ValueError("Error: JSON payload must be an object")
        return data

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            html = WEB_INDEX_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self) -> None:
        handlers = {
            "/api/transfer": handle_transfer_request,
            "/api/self-bias": handle_self_bias_request,
        }
        handler = handlers.get(self.path)
        if handler is None:
            self._send_json(404, {"ok": False, "error": "Unknown API endpoint"})
            return

        try:
            payload = self._read_json()
            result = handler(payload)
        except ValueError as err:
            self._send_json(400, {"ok": False, "error": str(err)})
            return

        self._send_json(200, result)

    def log_message(self, format: str, *args: Any) -> None:
        """Keep server stdout clean while running."""
        return


def serve_web_app(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Start the local JFET Analyzer web server and serve until interrupted."""
    server = ThreadingHTTPServer((host, port), JfetRequestHandler)
    print(f"JFET Analyzer Web UI running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nWeb server stopped.")
    finally:
        server.server_close()
