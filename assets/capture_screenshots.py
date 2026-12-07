from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent
FRONTEND_URL = "http://127.0.0.1:5173/"
SCREENSHOTS = ROOT / "screenshots"


def main() -> None:
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    console_messages: list[str] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.on("console", lambda message: console_messages.append(f"{message.type}: {message.text}"))
        page.on("pageerror", lambda error: console_messages.append(f"pageerror: {error}"))

        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.screenshot(path=SCREENSHOTS / "login.png", full_page=False)
        page.get_by_role("button", name="Sign in to demo workspace").click()
        page.get_by_role("heading", name="Engineering dashboard").wait_for()
        page.locator(".metric").first.wait_for()
        page.screenshot(path=SCREENSHOTS / "dashboard.png", full_page=False)

        page.get_by_role("button", name="Projects").click()
        page.locator("h1").get_by_text("Projects", exact=True).wait_for()
        page.get_by_text("Release Command Center").wait_for()
        page.screenshot(path=SCREENSHOTS / "projects.png", full_page=False)

        page.get_by_role("button", name="Issues").click()
        page.get_by_role("heading", name="Issue queue").wait_for()
        page.get_by_text("Create release readiness checklist").wait_for()
        page.screenshot(path=SCREENSHOTS / "issues.png", full_page=False)
        page.locator("article.issue-card").first.click()
        page.screenshot(path=SCREENSHOTS / "issue-details.png", full_page=False)

        mobile = browser.new_page(viewport={"width": 390, "height": 844})
        mobile.goto(FRONTEND_URL, wait_until="networkidle")
        mobile.get_by_role("button", name="Sign in to demo workspace").click()
        mobile.get_by_role("heading", name="Engineering dashboard").wait_for()
        mobile.locator(".metric").first.wait_for()
        mobile.screenshot(path=SCREENSHOTS / "mobile.png", full_page=False)

        browser.close()

    errors = [line for line in console_messages if line.startswith(("error:", "pageerror:"))]
    if errors:
        raise SystemExit("\n".join(errors))

    print("Screenshots captured without browser console errors.")


if __name__ == "__main__":
    main()
