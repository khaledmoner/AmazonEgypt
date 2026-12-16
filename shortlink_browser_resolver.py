"""Limited JS redirect resolver for 3rrood.com. Prints only verified Amazon EG destinations."""
import asyncio
import ipaddress
import socket
import sys
from urllib.parse import urlparse
from playwright.async_api import async_playwright


def allowed(url):
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or '').lower().rstrip('.')
        if parsed.scheme not in ('http', 'https') or not host or parsed.username or parsed.password or parsed.port not in (None, 80, 443):
            return False
        if host == 'localhost' or host.endswith(('.local', '.internal', '.localhost')):
            return False
        for rec in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM):
            if not ipaddress.ip_address(rec[4][0]).is_global:
                return False
        return True
    except Exception:
        return False


def is_amazon(url):
    host = (urlparse(url).hostname or '').lower().rstrip('.')
    return host == 'amazon.eg' or host.endswith('.amazon.eg')


async def main(url):
    if (urlparse(url).hostname or '').lower() not in ('3rrood.com', 'www.3rrood.com') or not allowed(url):
        return 2
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        try:
            ctx = await browser.new_context(locale='ar-EG', ignore_https_errors=False)
            page = await ctx.new_page()
            seen = []
            page.on('framenavigated', lambda frame: seen.append(frame.url) if frame == page.main_frame else None)
            async def filter_route(route):
                request = route.request
                if request.resource_type in ('image', 'media', 'font') or not allowed(request.url):
                    await route.abort()
                else:
                    await route.continue_()
            await page.route('**/*', filter_route)
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=13000)
            except Exception:
                pass
            for _ in range(12):
                if is_amazon(page.url) and allowed(page.url):
                    print(page.url)
                    return 0
                await page.wait_for_timeout(400)
            for item in reversed(seen):
                if is_amazon(item) and allowed(item):
                    print(item)
                    return 0
            return 1
        finally:
            await browser.close()


if __name__ == '__main__':
    try:
        raise SystemExit(asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else '')))
    except Exception as exc:
        print(f'{type(exc).__name__}: {str(exc)[:120]}', file=sys.stderr)
        raise SystemExit(1)
