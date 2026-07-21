from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('http://localhost:8080/src/pages/workstation.html')
    page.wait_for_load_state('networkidle')

    # Screenshot before click
    page.screenshot(path='C:/Users/32851/.claude/skills/webapp-testing/workstation_before.png', full_page=True)

    # Click the activity-publish card
    card = page.locator('[data-module="activity-publish"]')
    if card.count() > 0:
        card.click()
        page.wait_for_timeout(2000)
        page.screenshot(path='C:/Users/32851/.claude/skills/webapp-testing/workstation_after_click.png', full_page=True)
        print("Current URL after click:", page.url)
    else:
        print("Activity publish card not found")

    browser.close()
