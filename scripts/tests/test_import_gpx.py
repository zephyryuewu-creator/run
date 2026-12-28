import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(importlib.util.find_spec("garmin_fit_sdk"), "FIT SDK required")
class GPXImportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "FIT_OUT").mkdir()
        folder = self.root / "GPX_OUT"
        folder.mkdir()
        self.track = folder / "test.gpx"
        self.track.write_bytes(
            b'<gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg>'
            b'<trkpt lat="38.5" lon="-120.2"/><trkpt lat="40.7" lon="-120.95"/>'
            b"</trkseg></trk></gpx>"
        )
        (folder / "unlisted.gpx").write_bytes(b"must not be parsed")
        self.entry = {
            "file": self.track.name,
            "sha256": hashlib.sha256(self.track.read_bytes()).hexdigest(),
            "name": "Test Run",
            "start": "2026-12-13T07:08-08:00",
            "distance_miles": 5.01,
            "approx_minutes": 44,
        }
        self.catalog = self.root / "gpx-runs.json"
        self.catalog.write_text(json.dumps([self.entry]), encoding="utf-8")
        self.data = self.root / "activities.json"
        self.data.write_text("[]", encoding="utf-8")
        self.manifest = self.root / "data-source.json"
        self.manifest.write_text('{"sources": {}}', encoding="utf-8")

    def build(self):
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/import_fit.py"),
                "--activities",
                str(self.data),
                "--manifest",
                str(self.manifest),
            ],
            cwd=self.root,
            capture_output=True,
            check=False,
        )

    def test_untimed_route_uses_summary_once_without_fit(self):
        for _ in range(2):
            result = self.build()
            self.assertEqual(result.returncode, 0, result.stderr)
        (row,) = json.loads(self.data.read_text(encoding="utf-8"))
        self.assertEqual(row["summary_polyline"], "_p~iF~ps|U_ulLnnqC")
        self.assertEqual(row["start_date"], "2026-12-13T15:08:00Z")
        self.assertEqual(row["start_date_local"], "2026-12-13T07:08:00")
        self.assertEqual(row["moving_time"], "0:44:00")
        self.assertIn("≈44 min", row["name"])
        report = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.assertEqual(report["sources"]["gpx"], 1)
        self.assertEqual(report["record_count"], 1)
        self.assertEqual(report["distance_miles"], 5.01)
        self.assertEqual(report["duration_seconds"], 2640)

    def test_changed_file_cannot_inherit_another_runs_summary(self):
        self.track.write_bytes(self.track.read_bytes() + b" ")
        before = self.data.read_bytes(), self.manifest.read_bytes()
        self.assertNotEqual(self.build().returncode, 0)
        self.assertEqual((self.data.read_bytes(), self.manifest.read_bytes()), before)

    def test_unlisted_files_are_not_published(self):
        self.catalog.write_text("[]", encoding="utf-8")
        self.assertEqual(self.build().returncode, 0)
        self.assertEqual(json.loads(self.data.read_bytes()), [])
