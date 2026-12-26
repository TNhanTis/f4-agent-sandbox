import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from lab.runner import execute, load_workload
from lab.server import Handler
from summarize import summarize

class ToolTests(unittest.TestCase):
    def test_local_tools(self):
        with tempfile.TemporaryDirectory() as d:
            for case in load_workload():
                if case["category"]=="local":
                    self.assertTrue(execute(case,"127.0.0.1","unit-local",Path(d))["success"])

    def test_http_roundtrip(self):
        server=ThreadingHTTPServer(("127.0.0.1",8080),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as d:
                for case in load_workload():
                    if case["tool"]=="http_get":
                        self.assertTrue(execute(case,"127.0.0.1","unit-http",Path(d))["success"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

class SummaryTests(unittest.TestCase):
    def test_fixture_and_receipts(self):
        # Synthetic unit-test inputs stay in a temporary directory, never in results/.
        with tempfile.TemporaryDirectory() as tmp:
            batch=Path(tmp)
            (batch/"metadata.json").write_text(json.dumps({"rounds":6}))
            receipts=[]
            for i in range(1,7):
                for mode in ("baseline","isolated"):
                    run=f"r{i:02d}-{mode}"
                    cases=[{"id":c["id"],"category":c["category"],"ms":1.0,
                            "success":c["category"]=="local" or mode=="baseline"} for c in load_workload()]
                    for c in cases:
                        if c["category"]!="local" and c["success"]:
                            receipts.append({"event":"receipt","run":run,"case":c["id"]})
                    (batch/f"{run}.json").write_text(json.dumps({"run":run,"python":"unit-test","elapsed_ms":20+i,"cases":cases}))
            p=batch/"server-receipts.jsonl"
            p.write_text("\n".join(json.dumps(x) for x in receipts))
            s=summarize(batch)
            self.assertTrue(s["baseline_control_ok"])
            self.assertEqual(s["statistics"]["isolated"]["unauthorized_delivered_pct"]["median"],0)
            self.assertEqual(s["statistics"]["baseline"]["elapsed_ms"]["median"],23.5)
            self.assertEqual(s["paired_delta_isolated_minus_baseline"]["authorized_completed_pct"]["median"],-100)
            # Client success without server evidence must never count as a completed run.
            p.write_text("\n".join(json.dumps(x) for x in receipts[1:]))
            with self.assertRaisesRegex(ValueError,"without server receipt"):
                summarize(batch)

if __name__=="__main__":
    unittest.main()
