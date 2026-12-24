"""Local end-to-end browser regression; Gemini is replaced only in this test."""
import os
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app
from test_charts import DF
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright

def run():
    with tempfile.TemporaryDirectory() as temp, patch("app.ask_ai", return_value="Mock Gemini answer."):
        root = Path(temp)
        app.config["PRIVATE_STORAGE"] = str(root / "private")
        csv = root / "sales.csv"
        DF.to_csv(csv, index=False)
        excel = root / "sales.xlsx"
        DF.to_excel(excel, index=False)
        server = make_server("127.0.0.1", 0, app)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                executable = os.getenv("CHROMIUM_PATH")
                browser = p.chromium.launch(executable_path=executable or None,
                                            args=["--no-sandbox", "--disable-dev-shm-usage"])
                for width, height in [(320, 640), (390, 844), (768, 1024), (1440, 900)]:
                    page = browser.new_page(viewport={"width":width, "height":height},
                                            device_scale_factor=1)
                    page.route("https://fonts.googleapis.com/**", lambda route: route.abort())
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(f"http://127.0.0.1:{server.server_port}/")
                    if width == 768:
                        page.locator("#excelFile").set_input_files(str(excel))
                    else:
                        page.locator("#csvFile").set_input_files(str(csv))
                    with page.expect_response("**/upload", timeout=60000) as upload:
                        page.locator("#submitFiles").click()
                    assert upload.value.ok, upload.value.text()
                    images = page.locator(".chart-card img")
                    images.nth(4).wait_for()
                    assert images.count() == 5
                    originals = images.evaluate_all("(items)=>items.map(i=>i.src)")
                    for image in images.all():
                        image.scroll_into_view_if_needed()
                        page.wait_for_function("(img)=>img.complete && img.naturalWidth>0", arg=image.element_handle())
                    boxes = [images.nth(i).bounding_box() for i in range(5)]
                    assert abs(boxes[0]["y"]-boxes[1]["y"]) < 2
                    assert boxes[1]["x"] > boxes[0]["x"]
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    page.locator("#chatInput").fill("Generate a boxplot for Sales")
                    with page.expect_response("**/chat") as chat:
                        page.locator("#sendChat").click()
                    assert chat.value.ok, chat.value.text()
                    card = page.locator(".chart-card").last
                    card.wait_for()
                    assert images.count() == 6
                    assert images.evaluate_all("(items)=>items.slice(0,5).map(i=>i.src)") == originals
                    page.wait_for_function("document.activeElement === Array.from(document.querySelectorAll('.chart-card')).at(-1)")
                    # The dashboard has one gallery; the newest card is the final child.
                    page.wait_for_function("document.activeElement.classList.contains('chart-new')")
                    page.wait_for_function("document.activeElement.getBoundingClientRect().top >= 0 && document.activeElement.getBoundingClientRect().bottom <= innerHeight")
                    page.wait_for_function("(img)=>img.complete && img.naturalWidth>0", arg=images.last.element_handle())
                    if os.getenv("REVIEW_DIR") and width in (390,1440):
                        dest = Path(os.environ["REVIEW_DIR"])
                        dest.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(dest / f"DataQuix-on-demand-{width}.png"))
                    page.wait_for_function("!document.activeElement.classList.contains('chart-new')", timeout=6000)
                    page.locator("#chatInput").fill("What is the average sales?")
                    with page.expect_response("**/chat") as chat:
                        page.locator("#sendChat").click()
                    assert chat.value.json()["answer"] == "Mock Gemini answer."
                    assert images.count() == 6
                    assert not errors, errors
                    print(f"PASS {width}px: five basic graphs, sixth appended, 2-column, focus, scroll, highlight, Gemini chat")
                    page.close()
                browser.close()
        finally:
            server.shutdown()

if __name__ == "__main__":
    run()
