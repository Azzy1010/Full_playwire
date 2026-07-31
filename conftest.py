import os
import time
import shutil
import base64
import sys
import allure
from typing import TypedDict

from PySide6.QtWidgets import QApplication

import pytest
import pytest_html
from config import settings

from playwright.sync_api import sync_playwright

import Objects

from config.settings import HEADLESS, ENABLE_VIDEO, BROWSER, time_out
from utils import baseclass

if settings.platform == 'Web':
    # ==========================================
    # CREATE REQUIRED FOLDERS
    # ==========================================
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("videos", exist_ok=True)

    # ==========================================
    # CLEAN STALE REPORT ARTIFACTS FROM PREVIOUS RUN
    # ==========================================
    # Only these three are removed - nothing else under reports/ is touched
    # (e.g. any other files the GUI or user has placed there are left alone).
    for _stale_name in ("allure-report", "allure-results", "report.html"):
        _stale_path = os.path.join("reports", _stale_name)
        try:
            if os.path.isdir(_stale_path):
                shutil.rmtree(_stale_path, ignore_errors=True)
            elif os.path.isfile(_stale_path):
                os.remove(_stale_path)
        except Exception as e:
            print(f"Failed to remove {_stale_path}: {e}")

    # ==========================================
    # SELF HEAL FLAG
    # ==========================================
    self_heal = True


    # ==========================================
    # INTERACTIVE PAUSE RUNTIME CHECKER
    # ==========================================
    def check_pause_status(active_page=None):
        lock_file = os.path.join(os.getcwd(), ".pause_lock")
        if os.path.exists(lock_file):
            if active_page:
                active_page.set_default_timeout(0)  # Stop test execution timeouts while debugging

            print("\n⏸️ --- Test Execution Paused: Browser UI is fully active and interactive ---")
            while os.path.exists(lock_file):
                if active_page:
                    try:
                        # Keeps the browser engine's internal events loop ticking smoothly
                        active_page.evaluate("() => {}")
                    except Exception:
                        pass
                time.sleep(0.5)
            print("▶️ --- Test Execution Resumed ---")

            if active_page:
                active_page.set_default_timeout(time_out * 1000)  # Revert to standard fallback timeout


    # ==========================================
    # BROWSER FIXTURE
    # ==========================================
    app = QApplication(sys.argv)

    screen = app.primaryScreen()
    size = screen.size()


    @pytest.fixture(scope="session")
    def browser():
        with sync_playwright() as p:
            # Appended fixed resolution configuration metrics to force full viewports when headless

            if BROWSER == "chromium":
                launch_args = [
                    "--start-maximized",
                    f"--window-size={size.width()},{size.height()}",
                    '--auto-select-certificate-for-urls={"pattern":"https://localhost:8794","filter":{"SUBJECT":{"CN":"ADSS Default Admin"}}}'
                ]
                browser_instance = p.chromium.launch(headless=HEADLESS, args=launch_args)
            elif BROWSER == "firefox":
                browser_instance = p.firefox.launch(headless=HEADLESS)
            elif BROWSER == "webkit":
                launch_args = [
                    "--start-maximized",
                    f"--window-size={size.width()},{size.height()}",
                    '--auto-select-certificate-for-urls={"pattern":"https://localhost:8794","filter":{"SUBJECT":{"CN":"ADSS Default Admin"}}}'
                ]
                browser_instance = p.webkit.launch(headless=HEADLESS, args=launch_args)
            yield browser_instance

            browser_instance.close()

            # Cleanup temporary videos
            if os.path.exists("temp_videos"):
                try:
                    shutil.rmtree("temp_videos")
                except Exception as e:
                    print(f"Temp video cleanup failed: {e}")

    class ClientCertificate(TypedDict, total=False):
        origin: str
        pfxPath: str
        passphrase: str
        certPath: str
        keyPath: str

    # ==========================================
    # TARGET URL FIXTURE
    # ==========================================
    # Default fallback so unrelated test modules that never override this
    # don't hard-crash. Each environment-specific test module should define
    # its own module-scoped `target_url` fixture, e.g.:
    #
    #   @pytest.fixture(scope="module")
    #   def target_url():
    #       return Objects.url['npkd']
    #
    # This is resolved lazily at fixture-request time (per test module),
    # NOT at import/collection time, so it can't be clobbered by another
    # test file's module-level assignment the way Objects.base_orange was.
    @pytest.fixture(scope="module")
    def target_url():
        return Objects.base_orange

    # ==========================================
    # CONTEXT FIXTURE
    # ==========================================
    @pytest.fixture(scope="module")
    def context(browser, request, target_url):
        for root, dirs, files in os.walk("."):
            if "__pycache__" in dirs:
                shutil.rmtree(os.path.join(root, "__pycache__"))

        # Keep the legacy global in sync for any other code in the framework
        # that still reads Objects.base_orange directly (e.g. helper/page
        # objects). Safe here because this runs at fixture-execution time,
        # per module, not at import time.
        Objects.base_orange = target_url

        context_instance = browser.new_context(
            ignore_https_errors=True,
            no_viewport=True,  # Relies on the window-size arg bounds configured above
            record_video_dir="temp_videos" if ENABLE_VIDEO else None,
            record_video_size={"width": 1920, "height": 1080},
            client_certificates=[
                ClientCertificate(
                    origin=target_url,
                    pfxPath=r"E:\playwright_framework_with_gui\adss_default_admin.pfx",  # camelCase
                    passphrase="password"
                )
            ]
        )

        # ==========================================
        # OPEN DEFAULT PAGE
        # ==========================================
        initial_page = context_instance.new_page()
        initial_page.goto(
            target_url,
            timeout=(time_out * 1000) + 50000,
            wait_until="domcontentloaded"
        )
        relogin = initial_page.locator("//*[@id='re-login']")

        for i in range(5):
            if initial_page.locator("//*[@id='header-product-name']").is_visible(timeout=1000):
                break
            if relogin.is_visible(timeout=3000):
                relogin.click()
                break
            else:
                initial_page.goto(
                    target_url,
                    timeout=(time_out * 1000) + 50000,
                    wait_until="domcontentloaded"
                )
                time.sleep(2)

        # Catch structural initial pauses triggered from the control engine panel
        check_pause_status(initial_page)

        yield context_instance

        # ==========================================
        # WAIT BEFORE FINALIZATION
        # ==========================================
        time.sleep(2)

        video_tracking_list = []

        # ==========================================
        # COLLECT VIDEOS (Fixed variable scope isolation)
        # ==========================================
        if ENABLE_VIDEO:
            total_loops = int(os.environ.get("TEST_TOTAL_LOOPS", "1") or "1")
            loop_index = os.environ.get("TEST_LOOP_INDEX")
            # Only append a loop suffix when actually looping (>1), so a single
            # non-looped run keeps the plain "_tab_N.webm" name (exactly 1 video),
            # while each looped subprocess writes to its own distinct file
            # instead of colliding with (and overwriting/duplicating) the others.
            loop_suffix = f"_loop_{loop_index}" if total_loops > 1 and loop_index else ""
            for idx, open_page in enumerate(context_instance.pages):
                try:
                    if open_page.video:
                        target_video_path = f"videos/{request.node.name}_tab_{idx + 1}{loop_suffix}.webm"
                        video_tracking_list.append((open_page, open_page.video, target_video_path))
                except Exception as e:
                    print(f"Video collection failed: {e}")

        # ==========================================
        # CLOSE ALL PAGES CLEANLY
        # ==========================================
        for target_page in list(context_instance.pages):
            try:
                if not target_page.is_closed():
                    target_page.wait_for_timeout(1000)
                    target_page.close()
            except Exception as e:
                print(f"Page close failed: {e}")

        # ==========================================
        # WAIT FOR VIDEO FLUSH
        # ==========================================
        time.sleep(3)

        # ==========================================
        # CLOSE CONTEXT
        # ==========================================
        try:
            context_instance.close()
        except Exception as e:
            print(f"Context close failed: {e}")

        # ==========================================
        # SAVE VIDEOS
        # ==========================================
        if ENABLE_VIDEO:
            for _, video_object, destination_path in video_tracking_list:
                try:
                    time.sleep(1)
                    video_object.save_as(destination_path)
                    print(f"Video saved: {destination_path}")
                except Exception as e:
                    print(f"Video save failed: {e}")


    # ==========================================
    # PAGE FIXTURE
    # ==========================================
    @pytest.fixture(scope="module")
    def page(context):
        active_page = context.pages[0]
        active_page.set_default_timeout(time_out * 1000)
        active_page.set_default_navigation_timeout((time_out * 1000) + 30000)
        yield active_page


    # ==========================================
    # PYTEST REPORT HOOK
    # ==========================================
    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(item, call):
        outcome = yield

        report = outcome.get_result()

        setattr(item, "rep_" + report.when, report)

        extras = getattr(report, "extras", [])

        # ==========================================
        # SCREENSHOT ON FAILURE
        # ==========================================
        if report.when == "call" and report.failed:

            failure_page = item.funcargs.get("page")

            if failure_page:
                screenshot_path = f"screenshots/{item.name}.png"
                try:
                    failure_page.screenshot(path=screenshot_path, full_page=False)

                    with open(screenshot_path, "rb") as image_file:
                        image_bytes = image_file.read()

                    encoded_image = base64.b64encode(image_bytes).decode()

                    extras.append(
                        pytest_html.extras.image(
                            encoded_image,
                            name="Failure Screenshot"
                        )
                    )

                    # Allure attachment (separate mechanism from pytest_html.extras above -
                    # Allure does not read report.extras, so this call is required for the
                    # screenshot to show up in Allure reports)
                    allure.attach(
                        image_bytes,
                        name="Failure Screenshot",
                        attachment_type=allure.attachment_type.PNG
                    )
                except Exception as e:
                    print(f"Failed to capture screenshot: {e}")

        # ==========================================
        # ATTACH VIDEOS TO REPORT
        # ==========================================
        if report.when == "call":
            try:
                video_folder = "videos"
                if os.path.exists(video_folder):
                    for file_name in os.listdir(video_folder):
                        if file_name.startswith(item.name) and file_name.endswith(".webm"):
                            target_path = os.path.join(video_folder, file_name)
                            extras.append(
                                pytest_html.extras.url(target_path, name=file_name)
                            )
            except Exception as e:
                print(f"Video attachment failed: {e}")

        report.extras = extras
elif settings.platform == 'Mobile':
    from appium import webdriver


    @pytest.fixture(scope="function")
    def mobile_driver():
        caps = {
            "platformName": "Android",
            "deviceName": "emulator-5554",
            "automationName": "UiAutomator2",
            "app": "path/to/app.apk"
        }

        driver = webdriver.Remote("http://127.0.0.1:4723/wd/hub", caps)

        yield driver

        driver.quit()