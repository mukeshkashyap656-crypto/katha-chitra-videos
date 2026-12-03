"""Mehel ka 3D haal ek tasveer (plate) mein: python3 make_plate.py hall  (node_modules mein three chahiye: npm i three). Natija: <naam>.png (2720x3320).
CI par ye nahi chalta; tasveer repo mein rakhi hai."""
import asyncio, sys, subprocess, os, time
from playwright.async_api import async_playwright
name = sys.argv[1] if len(sys.argv) > 1 else "hall"
here = os.path.dirname(os.path.abspath(__file__))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8766", "--directory", here], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 1360, "height": 1660}, device_scale_factor=2)
        pg.on("pageerror", lambda e: print("err", e))
        await pg.goto(f"http://localhost:8766/{name}.html"); await pg.wait_for_function("window.ready===true", timeout=120000); await pg.wait_for_timeout(2000)
        await pg.screenshot(path=f"{here}/{name}.png"); await b.close()
try: asyncio.run(main())
finally: srv.terminate()
