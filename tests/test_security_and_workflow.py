"""Automated Security, RBAC, Analytics, and Workflow Verification Suite."""
import io
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Use isolated temp DB for tests
TMP_DB = Path(tempfile.gettempdir()) / "ews_test_suite.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["DATABASE_PATH"] = str(TMP_DB)

from app import create_app  # noqa: E402


class EWSSecurityAndWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.testing = True

    def _get_csrf(self, client, url="/login"):
        res = client.get(url)
        html = res.get_data(as_text=True)
        m = re.search(r'name="_csrf_token"\s+value="([^"]+)"', html)
        if not m:
            m = re.search(r'name="csrf-token"\s+content="([^"]+)"', html)
        return m.group(1) if m else ""

    def _login(self, client, username, password):
        csrf = self._get_csrf(client, "/login")
        return client.post(
            "/login",
            data={"_csrf_token": csrf, "identifier": username, "password": password},
            follow_redirects=True,
        )

    def test_01_seed_counts_and_unauthenticated_redirect(self):
        client = self.app.test_client()
        res = client.get("/")
        self.assertEqual(res.status_code, 302)
        self.assertIn("/login", res.headers["Location"])

        api_res = client.get("/api/dashboard/summary")
        self.assertEqual(api_res.status_code, 401)

    def test_02_rbac_role_isolation(self):
        c_pengamat = self.app.test_client()
        res = self._login(c_pengamat, "pengamat", "Pengamat@GGP2026!")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Dashboard Monitoring", res.get_data(as_text=True))

        # Pengamat cannot access Admin or Supervisor verification
        r_admin = c_pengamat.get("/admin/users")
        self.assertEqual(r_admin.status_code, 302)
        r_sup = c_pengamat.get("/supervisor/verifikasi")
        self.assertEqual(r_sup.status_code, 302)

        # Supervisor cannot access Admin
        c_sup = self.app.test_client()
        self._login(c_sup, "supervisor", "Supervisor@GGP2026!")
        r_sup_ok = c_sup.get("/supervisor/verifikasi")
        self.assertEqual(r_sup_ok.status_code, 200)
        r_sup_admin = c_sup.get("/admin/security")
        self.assertEqual(r_sup_admin.status_code, 302)

    def test_03_waf_antimalware_blocks_attacks(self):
        client = self.app.test_client()
        self._login(client, "admin", "Admin@GGP2026!")

        # SQLi in query string
        r_sqli = client.get("/api/observations?q=' OR '1'='1")
        self.assertEqual(r_sqli.status_code, 403)
        self.assertIn("Security Shield", r_sqli.get_data(as_text=True))

        # XSS in query string
        r_xss = client.get("/api/observations?q=<script>alert(1)</script>")
        self.assertEqual(r_xss.status_code, 403)

        # Path traversal
        r_trav = client.get("/api/observations?pg=../../etc/passwd")
        self.assertEqual(r_trav.status_code, 403)

        # Missing CSRF on POST
        r_nocsrf = client.post("/admin/users", data={"username": "evil"})
        self.assertEqual(r_nocsrf.status_code, 403)

        # Malware PE/EXE upload disguised as .csv
        csrf = self._get_csrf(client, "/admin/security")
        r_mal = client.post(
            "/admin/security",
            data={
                "_csrf_token": csrf,
                "csv_file": (io.BytesIO(b"MZ\x90\x00\x03\x00\x00\x00fake-exe-payload"), "payload.csv"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r_mal.status_code, 200)
        self.assertIn("signature file berbahaya", r_mal.get_data(as_text=True))

    def test_04_pengamat_submit_and_supervisor_acc_sync(self):
        c_peng = self.app.test_client()
        self._login(c_peng, "pengamat", "Pengamat@GGP2026!")
        csrf_p = self._get_csrf(c_peng, "/pengamat/input")

        r_sub = c_peng.post(
            "/pengamat/input",
            data={
                "_csrf_token": csrf_p,
                "pg": "PG 2",
                "region": "Wil 5",
                "block": "999TEST-A1",
                "obs_date": "2026-12-09",
                "age": "10 MG",
                "field_status": "PSSC",
                "clone": "CJ40",
                "foreman": "Boshinto",
                "observer": "Afan",
                "samples": "20",
                "hands": "180",
                "mb": "2",
                "mb_total": "2",
                "denom_mode": "samples",
                "lat": "-4.785123",
                "lng": "105.249123",
                "field_notes": "Uji alur kerja E2E",
            },
        )
        self.assertEqual(r_sub.status_code, 200)
        self.assertIn("berhasil dikirim ke antrian Supervisor", r_sub.get_data(as_text=True))

        # Before ACC, block 999TEST-A1 should NOT appear in approved dashboard observations
        r_before = c_peng.get("/api/observations?block=999TEST-A1")
        self.assertEqual(r_before.get_json()["total"], 0)

        # Supervisor approves it
        c_sup = self.app.test_client()
        self._login(c_sup, "supervisor", "Supervisor@GGP2026!")
        ver_html = c_sup.get("/supervisor/verifikasi").get_data(as_text=True)
        m = re.search(r'999TEST-A1.*?name="obs_id"\s+value="(\d+)"', ver_html, re.S)
        self.assertIsNotNone(m)
        obs_id = m.group(1)
        csrf_s = self._get_csrf(c_sup, "/supervisor/verifikasi")

        r_acc = c_sup.post(
            "/supervisor/verifikasi",
            data={
                "_csrf_token": csrf_s,
                "obs_id": obs_id,
                "decision": "approved",
                "review_note": "Sesuai verifikasi lapangan",
            },
        )
        self.assertEqual(r_acc.status_code, 200)
        self.assertIn("ACC / Disetujui", r_acc.get_data(as_text=True))

        # After ACC, block 999TEST-A1 MUST appear in live dashboard API, trace & map!
        r_after = c_sup.get("/api/observations?block=999TEST-A1")
        self.assertEqual(r_after.get_json()["total"], 1)

        r_sum = c_sup.get("/api/dashboard/summary?age=ALL")
        js = r_sum.get_json()
        self.assertTrue(js["ok"])
        self.assertGreaterEqual(js["kpis"]["total_observations"], 4948)
        self.assertGreater(len(js["trend"]["delta_pp"]), 0)
        self.assertTrue(any(m["block"] == "999TEST-A1" for m in js["map_markers"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
