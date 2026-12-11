import json
import unittest
from ocpp_simulator import (
    CALL,
    build_boot_notification,
    build_status_notification,
    generate_session_frames,
    parse_ocpp_frame,
)


class OcppSimulatorTests(unittest.TestCase):
    def test_boot_notification_frame_format(self):
        frame = build_boot_notification(vendor="EVBBC", model="DC-120", unique_id="u-1")
        decoded = json.loads(frame.to_json())
        self.assertEqual(decoded[0], CALL)
        self.assertEqual(decoded[1], "u-1")
        self.assertEqual(decoded[2], "BootNotification")
        self.assertEqual(decoded[3]["chargePointVendor"], "EVBBC")

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValueError):
            build_status_notification(1, "InvalidStatus")

    def test_generate_full_session_sequence(self):
        frames = generate_session_frames(delivered_kwh=25.0)
        actions = [f.action for f in frames]
        self.assertEqual(actions[0], "BootNotification")
        self.assertIn("Authorize", actions)
        self.assertIn("StartTransaction", actions)
        self.assertIn("MeterValues", actions)
        self.assertIn("StopTransaction", actions)
        self.assertEqual(actions[-1], "Heartbeat")
        stop = [f for f in frames if f.action == "StopTransaction"][0]
        self.assertEqual(stop.payload["meterStop"], 25000)

    def test_parse_callresult_and_callerror(self):
        res = parse_ocpp_frame('[3,"abc",{"status":"Accepted","interval":60}]')
        self.assertEqual(res["type"], "CALLRESULT")
        self.assertEqual(res["payload"]["status"], "Accepted")
        err = parse_ocpp_frame('[4,"abc","NotImplemented","Unsupported",{}]')
        self.assertEqual(err["type"], "CALLERROR")
        self.assertEqual(err["error_code"], "NotImplemented")


if __name__ == "__main__":
    unittest.main()
