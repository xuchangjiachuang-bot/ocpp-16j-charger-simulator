# OCPP 1.6J Charger Simulator & Pre-Shipment Commissioning Toolkit

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

A zero-dependency Python toolkit for Charge Point Operators (CPOs), EVSE integrators, and QA engineers to generate spec-compliant **OCPP 1.6J** JSON-RPC message frames, simulate full charging session lifecycles, and validate backend CSMS compatibility before hardware deployment.

> **Need a live OCPP CSMS sandbox to test against?**
> Try the hosted 8-language isolated OCPP demo environment at **[demo.evbbc.com](https://demo.evbbc.com/)**, or review the full engineering guide **[OCPP 1.6 & 1.6J Explained for CPOs](https://www.evbbc.com/en/guides/ocpp-16-explained/)**.

## Features

- **Zero-dependency core**: Runs on standard Python 3.10+ for offline frame generation, CI payload validation, and dry-run session scripting.
- **Optional live WebSocket mode**: Connect directly to any `ws://` or `wss://` OCPP 1.6J CSMS endpoint (`ocpp1.6` subprotocol) when `websockets` is installed.
- **Complete session lifecycle**:
  1. `BootNotification`
  2. `StatusNotification` (`Available` → `Preparing` → `Charging` → `Finishing` → `Available`)
  3. `Authorize`
  4. `StartTransaction`
  5. `MeterValues` (`Energy.Active.Import.Register`, `Power.Active.Import`, `SoC`)
  6. `StopTransaction`
  7. `Heartbeat`
- **Pre-shipment commissioning checklist**: Structured acceptance checklist in [`PRE_SHIPMENT_OCPP_CHECKLIST.md`](PRE_SHIPMENT_OCPP_CHECKLIST.md) for factory acceptance testing (FAT) of commercial DC fast chargers.

## Quick Start

### 1. Dry-run a full OCPP 1.6J charging session (no dependencies)

```bash
python ocpp_simulator.py --charge-point-id EVBBC-DC120-001 --dry-run --kwh 18.5
```

### 2. Validate CSMS CALLRESULT / CALLERROR responses

```python
from ocpp_simulator import build_boot_notification, parse_ocpp_frame

frame = build_boot_notification(
    vendor="EVBBC",
    model="DC-120-Dual-CCS2",
    firmware="2.4.1",
)
print(frame.to_json())
```

### 3. Live WebSocket test against an OCPP 1.6J CSMS

```bash
pip install websockets
python ocpp_simulator.py --csms-url wss://your-csms.example/ocpp/EVBBC-DC120-001 --id-tag RFID-DEMO-01
```

### 4. Run unit tests

```bash
python -m unittest discover -v
```

## Related Engineering Guides & Hardware References

- [OCPP 1.6 & 1.6J Technical Guide for CPOs](https://www.evbbc.com/en/guides/ocpp-16-explained/)
- [White-Label EV Charging Management Platform (CSMS)](https://www.evbbc.com/en/software/charging-management-platform/)
- [Mobile EV Charging Dispatch Software](https://www.evbbc.com/en/software/mobile-ev-charging-dispatch-platform/)
- [Commercial DC Fast Chargers (40kW–480kW)](https://www.evbbc.com/en/products/dc-fast-chargers/)
- [Live 8-Language OCPP Sandbox](https://demo.evbbc.com/)

## License

MIT © [EVBBC (Xuchang Jiachuang New Energy Technology Co., Ltd.)](https://www.evbbc.com/en/)
