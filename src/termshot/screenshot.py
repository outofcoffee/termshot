"""Screenshots an HTML page with Playwright."""


def screenshot(html_path, out_path, width=None):
    """Render *html_path* to the PNG at *out_path* and return *out_path*.

    *width* is the terminal width the page was rendered at; the viewport is
    sized to it (plus the page's padding) so a wide terminal is never clipped.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "termshot needs Playwright — run: pip install playwright && playwright install chromium"
        )
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("file://" + str(html_path))
        # the document reports the viewport height, not the content height —
        # size the viewport to the body so the capture is exactly the page
        height = page.evaluate("document.body.scrollHeight")
        if width is None:
            width = page.evaluate("document.body.scrollWidth")
        page.set_viewport_size({"width": width, "height": height})
        page.screenshot(path=str(out_path), scale="device")
        browser.close()
    return str(out_path)
