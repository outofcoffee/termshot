# screenshot-capture Specification

## Purpose
How termshot turns the styled HTML page into a PNG: Playwright's Chromium,
the viewport sized to the content so a wide terminal is never clipped, and
errors that name the fix.

## Requirements

### Requirement: The page is rendered with Chromium
`termshot` SHALL render the HTML page with Playwright's Chromium and write
the PNG to the given path.

#### Scenario: A page is captured
- **WHEN** the page is rendered
- **THEN** a PNG exists at the output path

### Requirement: The viewport is sized to the content
The viewport SHALL be sized to the page's content before the capture, so
the screenshot is exactly the page — no clipped terminal, no empty canvas
below it.

#### Scenario: A wide terminal
- **WHEN** the terminal is 1400 pixels wide
- **THEN** the viewport is wide enough to show all 1400 pixels

#### Scenario: A short page
- **WHEN** the page is short
- **THEN** the capture is exactly the page's height

### Requirement: The PNG is device-scale
The capture SHALL use device scale, so the PNG is crisp on high-density
screens.

#### Scenario: A high-density display
- **WHEN** the page is captured
- **THEN** the PNG is rendered at device scale

### Requirement: Missing Playwright is a named error
When Playwright is not importable, the tool SHALL raise a RuntimeError
naming the fix — `pip install playwright && playwright install chromium` —
rather than a raw ImportError.

#### Scenario: Playwright missing
- **WHEN** Playwright is not installed
- **THEN** the error names the fix

### Requirement: A browser failure is a clean error
When the browser cannot be launched or the page fails to load, the tool
SHALL surface a clear error naming the fix, never an uncaught traceback.

#### Scenario: The browser is missing
- **WHEN** the Chromium executable is absent
- **THEN** the error names the fix (`playwright install chromium`)
