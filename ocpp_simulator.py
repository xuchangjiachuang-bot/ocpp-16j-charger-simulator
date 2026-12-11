"""Lightweight OCPP 1.6J JSON-RPC message builder and session simulator.

Zero external dependencies for frame generation, validation, and dry-run simulation.
Install `websockets` only if connecting to a live OCPP 1.6J WebSocket CSMS.
"""
from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import sys
import uuid
from typing import Any

CALL = 2
CALLRESULT = 3
CALLERROR = 4


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass(frozen=True)
class OcppCall:
    unique_id: str
    action: str
    payload: dict[str, Any]

    def to_list(self) -> list[Any]:
        return [CALL, self.unique_id, self.action, self.payload]

    def to_json(self) -> str:
        return json.dumps(self.to_list(), separators=(",", ":"))


def _make_call(action: str, payload: dict[str, Any], unique_id: str | None = None) -> OcppCall:
    return OcppCall(unique_id=unique_id or str(uuid.uuid4()), action=action, payload=payload)


def build_boot_notification(
    vendor: str = "EVBBC",
    model: str = "DC-120-Dual-CCS2",
    serial: str = "EVBBC-2026-0001",
    firmware: str = "2.4.1",
    unique_id: str | None = None,
) -> OcppCall:
    return _make_call(
        "BootNotification",
        {
            "chargePointVendor": vendor,
            "chargePointModel": model,
            "chargePointSerialNumber": serial,
            "firmwareVersion": firmware,
        },
        unique_id=unique_id,
    )


def build_heartbeat(unique_id: str | None = None) -> OcppCall:
    return _make_call("Heartbeat", {}, unique_id=unique_id)


def build_status_notification(
    connector_id: int,
    status: str,
    error_code: str = "NoError",
    timestamp: str | None = None,
    unique_id: str | None = None,
) -> OcppCall:
    valid_statuses = {
        "Available",
        "Preparing",
        "Charging",
        "SuspendedEVSE",
        "SuspendedEV",
        "Finishing",
        "Reserved",
        "Unavailable",
        "Faulted",
    }
    if status not in valid_statuses:
        raise ValueError(f"Unsupported OCPP 1.6J status: {status}")
    return _make_call(
        "StatusNotification",
        {
            "connectorId": connector_id,
            "errorCode": error_code,
            "status": status,
            "timestamp": timestamp or utc_now_iso(),
        },
        unique_id=unique_id,
    )


def build_authorize(id_tag: str, unique_id: str | None = None) -> OcppCall:
    return _make_call("Authorize", {"idTag": id_tag}, unique_id=unique_id)


def build_start_transaction(
    connector_id: int,
    id_tag: str,
    meter_start_wh: int = 0,
    timestamp: str | None = None,
    unique_id: str | None = None,
) -> OcppCall:
    return _make_call(
        "StartTransaction",
        {
            "connectorId": connector_id,
            "idTag": id_tag,
            "meterStart": int(meter_start_wh),
            "timestamp": timestamp or utc_now_iso(),
        },
        unique_id=unique_id,
    )


def build_meter_values(
    connector_id: int,
    transaction_id: int,
    energy_wh: int,
    power_w: int,
    soc_percent: int,
    timestamp: str | None = None,
    unique_id: str | None = None,
) -> OcppCall:
    return _make_call(
        "MeterValues",
        {
            "connectorId": connector_id,
            "transactionId": transaction_id,
            "meterValue": [
                {
                    "timestamp": timestamp or utc_now_iso(),
                    "sampledValue": [
                        {
                            "value": str(int(energy_wh)),
                            "measurand": "Energy.Active.Import.Register",
                            "unit": "Wh",
                        },
                        {
                            "value": str(int(power_w)),
                            "measurand": "Power.Active.Import",
                            "unit": "W",
                        },
                        {
                            "value": str(int(soc_percent)),
                            "measurand": "SoC",
                            "unit": "Percent",
                        },
                    ],
                }
            ],
        },
        unique_id=unique_id,
    )


def build_stop_transaction(
    transaction_id: int,
    id_tag: str,
    meter_stop_wh: int,
    reason: str = "EVDisconnected",
    timestamp: str | None = None,
    unique_id: str | None = None,
) -> OcppCall:
    return _make_call(
        "StopTransaction",
        {
            "transactionId": transaction_id,
            "idTag": id_tag,
            "meterStop": int(meter_stop_wh),
            "timestamp": timestamp or utc_now_iso(),
            "reason": reason,
        },
        unique_id=unique_id,
    )


def parse_ocpp_frame(raw: str) -> dict[str, Any]:
    data = json.loads(raw)
    if not isinstance(data, list) or len(data) < 3:
        raise ValueError("Invalid OCPP JSON-RPC frame")
    msg_type = data[0]
    if msg_type == CALL and len(data) == 4:
        return {"type": "CALL", "unique_id": data[1], "action": data[2], "payload": data[3]}
    if msg_type == CALLRESULT and len(data) == 3:
        return {"type": "CALLRESULT", "unique_id": data[1], "payload": data[2]}
    if msg_type == CALLERROR and len(data) >= 5:
        return {
            "type": "CALLERROR",
            "unique_id": data[1],
            "error_code": data[2],
            "error_description": data[3],
            "error_details": data[4],
        }
    raise ValueError(f"Unrecognized OCPP frame type: {msg_type}")


def generate_session_frames(
    charge_point_id: str = "EVBBC-DC120-001",
    id_tag: str = "RFID-DEMO-01",
    connector_id: int = 1,
    delivered_kwh: float = 18.5,
    power_kw: float = 120.0,
    transaction_id: int = 1001,
) -> list[OcppCall]:
    total_wh = int(round(delivered_kwh * 1000))
    mid_wh = total_wh // 2
    return [
        build_boot_notification(serial=charge_point_id),
        build_status_notification(connector_id, "Available"),
        build_status_notification(connector_id, "Preparing"),
        build_authorize(id_tag),
        build_start_transaction(connector_id, id_tag, meter_start_wh=0),
        build_status_notification(connector_id, "Charging"),
        build_meter_values(
            connector_id,
            transaction_id=transaction_id,
            energy_wh=mid_wh,
            power_w=int(power_kw * 1000),
            soc_percent=54,
        ),
        build_meter_values(
            connector_id,
            transaction_id=transaction_id,
            energy_wh=total_wh,
            power_w=int(power_kw * 800),
            soc_percent=80,
        ),
        build_status_notification(connector_id, "Finishing"),
        build_stop_transaction(transaction_id, id_tag, meter_stop_wh=total_wh),
        build_status_notification(connector_id, "Available"),
        build_heartbeat(),
    ]


async def run_live_session(csms_url: str, frames: list[OcppCall]) -> None:
    try:
        import websockets  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install `websockets` (`pip install websockets`) for live CSMS tests.") from exc

    async with websockets.connect(csms_url, subprotocols=["ocpp1.6"]) as ws:
        tx_id = 1001
        for call in frames:
            payload = dict(call.payload)
            if call.action in ("MeterValues", "StopTransaction"):
                payload["transactionId"] = tx_id
            outbound = OcppCall(call.unique_id, call.action, payload)
            print(">>", outbound.to_json())
            await ws.send(outbound.to_json())
            raw_reply = await asyncio.wait_for(ws.recv(), timeout=15)
            print("<<", raw_reply)
            parsed = parse_ocpp_frame(raw_reply)
            if call.action == "StartTransaction" and parsed["type"] == "CALLRESULT":
                tx_id = int(parsed["payload"].get("transactionId", tx_id))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EVBBC OCPP 1.6J Charger Simulator")
    parser.add_argument("--charge-point-id", default="EVBBC-DC120-001")
    parser.add_argument("--id-tag", default="RFID-DEMO-01")
    parser.add_argument("--connector-id", type=int, default=1)
    parser.add_argument("--kwh", type=float, default=18.5)
    parser.add_argument("--power-kw", type=float, default=120.0)
    parser.add_argument("--csms-url", default="", help="Live ws:// or wss:// OCPP 1.6J CSMS URL")
    parser.add_argument("--dry-run", action="store_true", help="Print OCPP JSON-RPC frames without network I/O")
    args = parser.parse_args(argv)

    frames = generate_session_frames(
        charge_point_id=args.charge_point_id,
        id_tag=args.id_tag,
        connector_id=args.connector_id,
        delivered_kwh=args.kwh,
        power_kw=args.power_kw,
    )
    if args.dry_run or not args.csms_url:
        for frame in frames:
            print(frame.to_json())
        return 0

    asyncio.run(run_live_session(args.csms_url, frames))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
