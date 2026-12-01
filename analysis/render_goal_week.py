"""Render the local HTML research deck, check layout and seal its product hashes.

Uses the host's Playwright/Chromium and PyMuPDF installation, outside scientific locks.
"""

import argparse
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path

import pymupdf
from playwright.sync_api import sync_playwright


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(package, browser_executable=None):
    package = Path(package).resolve()
    manifest_path = package / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    for name, expected in manifest['products'].items():
        path = (package / name).resolve()
        if not path.is_relative_to(package) or digest(path) != expected:
            raise ValueError(f'Existing product changed before rendering: {name}')
    if (package / 'presentation.pdf').exists():
        raise ValueError('Rendering requires an unrendered package; preserve the old PDF')
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=browser_executable, headless=True)
        page = browser.new_page(viewport={'width': 1400, 'height': 820}, device_scale_factor=1)
        page.route('http://**/*', lambda route: route.abort())
        page.route('https://**/*', lambda route: route.abort())
        page.goto((package / 'presentation.html').as_uri(), wait_until='load')
        page.evaluate('document.fonts.ready')
        slides = page.locator('.slide')
        if slides.count() != 10:
            raise ValueError('Exactly ten slides required')
        problems = page.evaluate('''() => {
          const issues = [];
          for (const [i, slide] of [...document.querySelectorAll('.slide')].entries()) {
            const frame = slide.getBoundingClientRect();
            const footer = slide.querySelector('.source').getBoundingClientRect();
            for (const el of slide.querySelectorAll('h1,p,table,img')) {
              const r = el.getBoundingClientRect();
              if (r.left < frame.left || r.right > frame.right || r.top < frame.top ||
                  r.bottom > footer.top - 10 || el.scrollWidth > el.clientWidth + 2 ||
                  el.scrollHeight > el.clientHeight + 2) {
                issues.push({slide:i+1, tag:el.tagName, text:el.textContent.slice(0,100),
                  bottom:r.bottom-frame.top, footer:footer.top-frame.top});
              }
              if (el.tagName === 'IMG' && !el.naturalWidth) issues.push({slide:i+1,image:'missing'});
            }
          }
          return issues;
        }''')
        if problems:
            browser.close()
            raise ValueError(f'Layout problems: {problems}')
        previews = package / 'previews'
        previews.mkdir(exist_ok=False)
        for i in range(slides.count()):
            slides.nth(i).screenshot(path=str(previews / f'slide-{i+1:02}.png'))
        page.pdf(path=str(package / 'presentation.pdf'), prefer_css_page_size=True,
                 print_background=True, display_header_footer=False)
        browser_version = browser.version
        browser.close()
    document = pymupdf.open(package / 'presentation.pdf')
    if len(document) != 10:
        raise ValueError(f'Expected ten PDF pages, found {len(document)}')
    for number, pdf_page in enumerate(document, 1):
        if len(pdf_page.get_text().strip()) < 100:
            raise ValueError(f'Missing text on PDF page {number}')
        pdf_page.get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25)).save(
            previews / f'pdf-{number:02}.png')
    receipt = {
        'renderer': 'Playwright Chromium print from local HTML, PDF pages rendered with PyMuPDF',
        'python': platform.python_version(), 'playwright': importlib.metadata.version('playwright'),
        'pymupdf': importlib.metadata.version('pymupdf'), 'chromium': browser_version,
        'browser_executable': browser_executable or 'Playwright default installed Chromium',
        'renderer_source_sha256': digest(__file__), 'network': 'blocked during rendering',
        'slides': 10, 'pdf_pages': len(document), 'layout_issues': problems,
        'manual_visual_review': 'required before distribution; see repository execution report',
    }
    document.close()
    (package / 'render_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    manifest['render'] = receipt
    manifest['products'] = {str(p.relative_to(package)): digest(p)
                            for p in sorted(package.rglob('*')) if p.is_file() and p != manifest_path}
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--browser-executable')
    args = parser.parse_args()
    print(json.dumps(render(args.package, args.browser_executable), indent=2))
