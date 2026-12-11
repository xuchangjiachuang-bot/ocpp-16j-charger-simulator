# Pre-Shipment OCPP 1.6J Factory Acceptance Checklist (FAT)

Before shipping commercial AC or DC EV chargers to a CPO site, verify these OCPP 1.6J integration items against your staging CSMS (or an isolated sandbox such as [demo.evbbc.com](https://demo.evbbc.com/)):

## 1. Connection & Security Profile
- [ ] WebSocket connects with subprotocol `ocpp1.6`
- [ ] Security profile confirmed (`Basic Auth over TLS` / Profile 2 or client certs / Profile 3)
- [ ] Automatic exponential backoff reconnection after cellular/Ethernet drop
- [ ] `BootNotification` returns `Accepted` and syncs clock + `Heartbeat` interval

## 2. Core Transaction Profile
- [ ] `StatusNotification` transitions accurately (`Available` -> `Preparing` -> `Charging` -> `SuspendedEV` -> `Finishing` -> `Available`)
- [ ] `Authorize` validates RFID / App `idTag` and rejects `Invalid` / `Expired` tags
- [ ] `StartTransaction` logs accurate `meterStart` (Wh) and persists `transactionId`
- [ ] `MeterValues` reports `Energy.Active.Import.Register`, `Power.Active.Import`, `Current.Import`, `Voltage`, and DC `SoC`
- [ ] `StopTransaction` delivers `meterStop`, `reason`, and offline queued transactions after reconnect

## 3. Remote Operations & Smart Charging
- [ ] `RemoteStartTransaction` & `RemoteStopTransaction`
- [ ] `Reset` (`Soft` and `Hard`) and `UnlockConnector`
- [ ] `ChangeConfiguration` / `GetConfiguration` (`MeterValueSampleInterval`, `HeartbeatInterval`)
- [ ] `SetChargingProfile` dynamic load management (DLM) verification for multi-charger depots

For a deeper walkthrough of OCPP 1.6J commands, security profiles, and OCPP 2.0.1 scoping, see [EVBBC's OCPP 1.6 Explained Guide](https://www.evbbc.com/en/guides/ocpp-16-explained/).
