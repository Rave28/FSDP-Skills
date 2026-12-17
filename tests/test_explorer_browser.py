"""Exercise the real static Explorer in a local Chrome process when available."""
import functools
import http.server
import pathlib
import shutil
import subprocess
import tempfile
import threading
import unittest

CHROME = shutil.which("google-chrome") or shutil.which("chromium")
ROOT = pathlib.Path(__file__).resolve().parents[1]
HARNESS = """<!doctype html><meta charset="utf-8"><output>WAIT</output>
<div id="frames"></div>
<script>
function loadFrame(width) {
  return new Promise(resolve => {
    const frame = document.createElement("iframe");
    frame.width = width;
    frame.height = 820;
    frame.onload = () => resolve(frame.contentDocument);
    frame.src = "index.html";
    document.querySelector("#frames").append(frame);
  });
}
function check(ok, label) { if (!ok) throw Error(label); }
(async () => {
  let doc;
  const el = selector => doc.querySelector(selector);
  const output = document.querySelector("output");
  try {
    for (const width of [320,375,768,1280]) {
      doc = await loadFrame(width);
      check(doc.defaultView.innerWidth === width, "viewport " + width);
      for (let tries = 0; tries < 100 && !el("#results h3 a"); tries++) {
        await new Promise(resolve => setTimeout(resolve, 10));
      }
      check(el("#results h3 a"), "catalog at " + width);
      check(doc.documentElement.scrollWidth <= width, "overflow at " + width);
      check(el("#filters").open === (width > 760), "filters at " + width);
    }
    check(doc.querySelectorAll("#results article").length === 12, "initial page");
    check(el("#select-results").hidden, "unfiltered bulk hidden");
    el("#more").click();
    check(doc.querySelectorAll("#results article").length === 24, "next page");
    for (const [key, size] of Object.entries({decide:2, discover:2, prove:2, design:3})) {
      el('[data-task="' + key + '"]').click();
      check(doc.querySelectorAll("#results article").length === size, key);
    }
    el('[data-task="decide"]').click();
    check(!el("#select-results").hidden && !el("#select-results").disabled, "task bulk enabled");
    el("#select-results").click();
    check(el("#basket").open && el("#basket-count").textContent === "2", "task bulk selection");
    check(el("#commands").textContent.includes("target-first-inference") && el("#commands").textContent.includes("fsdp-observability-design"), "task commands");
    while (el("#basket-list button")) el("#basket-list button").click();
    el("#basket").close();
    await new Promise(resolve => setTimeout(resolve, 50));
    const input = el("#query");
    function search(q) {
      input.value = q;
      input.dispatchEvent(new Event("input", {bubbles:true}));
      el("#filter-form").requestSubmit();
    }
    search("heat recovery");
    check(el("#results h3 a").href.includes("energy-and-exergy-system-design"), "multiword ranking");
    search("target-first-inference");
    check(doc.activeElement === el("#results h3 a"), "focus first result");
    doc.activeElement.click();
    check(el("#detail").open && el("#detail-title").textContent === "Target First Inference", "detail");
    el("#detail").close();
    await new Promise(resolve => setTimeout(resolve, 50));
    el("[data-skill-selection]").click();
    search("noresultxyz");
    check(doc.activeElement === el(".empty button"), "focus reset");
    doc.activeElement.click();
    check(doc.activeElement === input && el("#basket-count").textContent === "1", "recover");
    el("#open-basket").click();
    check(el("#commands").textContent.includes("target-first-inference"), "selection");
    el("#basket-list button").click();
    check(el("#copy-commands").disabled && !el("#commands").textContent, "remove");
    output.textContent = "PASS";
  } catch (error) { output.textContent = String(error); }
})();
</script>"""


@unittest.skipUnless(CHROME, "Chrome unavailable")
class ExplorerBrowser(unittest.TestCase):
    def test_discovery_and_recovery(self):
        with tempfile.TemporaryDirectory() as folder:
            site = pathlib.Path(folder) / "site"
            shutil.copytree(ROOT / "site", site)
            (site / "check.html").write_text(HARNESS, encoding="utf-8")
            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                try:
                    run = subprocess.run([
                        CHROME, "--headless", "--disable-gpu", "--no-first-run",
                        f"--user-data-dir={folder}/profile", "--virtual-time-budget=7000",
                        "--dump-dom", f"http://127.0.0.1:{server.server_port}/check.html"
                    ], capture_output=True, text=True, timeout=35)
                    self.assertEqual(run.returncode, 0, run.stderr[-600:])
                    self.assertIn("<output>PASS</output>", run.stdout[:500], run.stdout[:500])
                finally:
                    server.shutdown()
                    worker.join()
