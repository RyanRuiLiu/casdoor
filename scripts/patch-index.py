#!/usr/bin/env python3
import re
import sys
from pathlib import Path

OWN_FAVICON_PNG = "https://ryanliu.cn/favicon-192x192.png"
OWN_FAVICON_ICO = "https://ryanliu.cn/favicon.ico"
OWN_APPLE_TOUCH = "https://ryanliu.cn/apple-touch-icon.png"
OWN_MANIFEST = "/manifest.webmanifest?application=admin%2Fapp-ryanliu"
OWN_DESCRIPTION = "Ryan Liu 账号中心 - 登录与账号管理"

REPLACEMENTS = {
    "Casdoor failed to load": "页面加载失败",
    "Casdoor is taking too long to load": "页面加载超时",
    "Your browser may be too old to run Casdoor. Please open this page in a recent version of Chrome, Edge, Firefox or Safari.": "您的浏览器版本可能过低，请使用最新版 Chrome、Edge、Firefox 或 Safari 访问。",
    "If this page was opened inside an app's built-in login window, sign in with your system browser instead.": "如页面在应用内置窗口中打开，请改用系统浏览器登录。",
}

ICON_LINKS = (
    f'<link rel="icon" type="image/png" sizes="192x192" href="{OWN_FAVICON_PNG}" />\n'
    f'    <link rel="icon" href="{OWN_FAVICON_ICO}" sizes="16x16 32x32 48x48" />'
)
APPLE_ICON = f'<link rel="apple-touch-icon" type="image/png" sizes="180x180" href="{OWN_APPLE_TOUCH}" />'
MANIFEST_LINK = f'<link rel="manifest" href="{OWN_MANIFEST}" />'
DESCRIPTION = f'<meta name="description" content="{OWN_DESCRIPTION}" />'

TITLE = r"""<title>账号登录 - Ryan Liu</title>
<script>
(function () {
  var path = location.pathname.replace(/\/+$/, "") || "/";
  if (path === "/login/built-in") {
    document.title = "管理员登录 - Ryan Liu";
    return;
  }
  if (path === "/account") {
    document.title = "账号中心 - Ryan Liu";
    return;
  }
  var publicPrefixes = ["/login", "/signup", "/forget", "/update-password", "/callback", "/cas", "/telegram-login", "/captcha", "/mfa/push-confirm", "/ciba", "/vault-connect", "/consent", "/prompt", "/result", "/select-plan", "/buy-plan", "/qrcode", "/marketplace/theme-preview", "/.well-known/openid-configuration"];
  if (path === "/" || path === "/init-admin") {
    document.title = "账号登录 - Ryan Liu";
    return;
  }
  for (var i = 0; i < publicPrefixes.length; i++) {
    if (path === publicPrefixes[i] || path.indexOf(publicPrefixes[i] + "/") === 0) {
      document.title = "账号登录 - Ryan Liu";
      return;
    }
  }
})();
</script>"""


def main(path: Path) -> None:
    html = path.read_text(encoding="utf-8")

    for old, new in REPLACEMENTS.items():
        if old not in html:
            raise SystemExit(f"missing expected text: {old}")
        html = html.replace(old, new)

    html = re.sub(r"\s*<!-- routers/static_filter\.go rewrites this exact URL.*?-->", "", html, count=1, flags=re.DOTALL)
    html, html_count = re.subn(r"<html[^>]*>", '<html lang="zh-CN">', html, count=1)
    html, icon_count = re.subn(r'<link[^>]+rel=["\']icon["\'][^>]*>', ICON_LINKS, html, count=1)
    html, apple_count = re.subn(r'<link[^>]+rel=["\']apple-touch-icon["\'][^>]*>', APPLE_ICON, html, count=1)
    html, manifest_count = re.subn(r'<link[^>]+rel=["\']manifest["\'][^>]*>', MANIFEST_LINK, html, count=1)
    html, meta_count = re.subn(r'<meta[^>]+name=["\']description["\'][^>]*>', DESCRIPTION, html, count=1)
    html, title_count = re.subn(r"<title[^>]*>.*?</title>", TITLE, html, count=1, flags=re.DOTALL)

    if (
        html_count != 1
        or icon_count != 1
        or apple_count != 1
        or manifest_count != 1
        or meta_count != 1
        or title_count != 1
        or OWN_FAVICON_PNG not in html
        or OWN_FAVICON_ICO not in html
        or OWN_APPLE_TOUCH not in html
        or OWN_MANIFEST not in html
        or OWN_DESCRIPTION not in html
        or 'lang="zh-CN"' not in html
        or "cdn.casbin.org" in html
        or "Casdoor" in html
    ):
        raise SystemExit("index.html patch failed")

    path.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))