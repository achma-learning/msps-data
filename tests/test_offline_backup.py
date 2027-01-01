"""The offline copy: what happens when a hacker, or a mistake, damages GitHub or the drive. Small local repositories."""
import hashlib, io, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import offline_backup as ob  # noqa: E402


class Offline(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.src, self.drive = self.root / "github" / "msps-data", self.root / "drive"
        self.src.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "t"); self.git("config", "user.email", "t@example.org")
        self.put("archive/t/guide é.pdf", b"%PDF guide"); self.put("archive/t/b.pdf", b"%PDF b\r\n")
        self.put("README.md", b"one"); self.catalogue(b"%PDF b\r\n"); self.commit()
        p = mock.patch.object(ob, "PUBLIC", ["msps-data"]); p.start(); self.addCleanup(p.stop); self.addCleanup(self.tmp.cleanup)

    def git(self, *a):
        subprocess.run(["git", *a], cwd=self.src, check=True, capture_output=True)

    def put(self, path, data):
        (self.src / path).parent.mkdir(parents=True, exist_ok=True); (self.src / path).write_bytes(data)

    def catalogue(self, data):
        self.put("data/documents.yml", f"documents:\n- id: b\n  file: archive/t/b.pdf\n  sha256: {hashlib.sha256(data).hexdigest()}\n".encode())

    def commit(self, *more):
        self.git("add", "-A"); self.git("commit", "-qm", "x", *more)

    def run_it(self, *args):
        with redirect_stdout(io.StringIO()) as out, mock.patch.object(sys, "argv", ["x", *map(str, args), "--source", f"{self.root}/github/"]):
            return ob.main(), out.getvalue()

    def test_update_then_rebuild_from_the_drive_alone(self):
        self.assertEqual(self.run_it("update", self.drive)[0], 0)
        self.put("README.md", b"two"); self.commit()          # an ordinary change raises no alert
        self.assertEqual(self.run_it("update", self.drive)[0], 0)
        self.src.rename(self.root / "gone")                    # GitHub is lost
        code, out = self.run_it("restore", self.drive, self.root / "new")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / "new/msps-data/archive/t/b.pdf").read_bytes(), b"%PDF b\r\n")
        self.assertEqual((self.root / "new/msps-data/README.md").read_bytes(), b"two")

    def test_rewritten_history_is_refused(self):
        self.run_it("update", self.drive)
        self.git("rm", "-q", "archive/t/b.pdf"); self.commit("--amend")
        code, out = self.run_it("update", self.drive)
        self.assertEqual(code, 1); self.assertIn("REWRITTEN", out)
        self.assertEqual(self.run_it("check", self.drive)[0], 0)  # the drive still has the good version

    def test_document_and_list_changed_together(self):
        self.run_it("update", self.drive)
        self.put("archive/t/b.pdf", b"%PDF forged"); self.catalogue(b"%PDF forged"); self.git("rm", "-q", "archive/t/guide é.pdf"); self.commit()
        for _ in range(2):  # the drive does not learn the forged file: the alert stays
            code, out = self.run_it("update", self.drive)
            self.assertEqual(code, 1)
            self.assertIn("changed since the drive first saw it: archive/t/b.pdf", out)
            self.assertIn("disappeared from main: archive/t/guide é.pdf", out)

    def test_damaged_drive(self):
        self.run_it("update", self.drive)
        packs = [p for p in (self.drive / "msps-data.git/objects").rglob("*") if p.is_file() and p.suffix != ".idx"]
        for p in packs:
            p.chmod(0o644); b = bytearray(p.read_bytes()); b[len(b) // 2] ^= 0xFF; p.write_bytes(b)
        self.assertEqual(self.run_it("check", self.drive)[0], 1)


if __name__ == "__main__":
    unittest.main()
