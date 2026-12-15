"""Build Warm Editorial (portfolio/warm-editorial) — standalone Index.html.

Same pipeline as portfolio/v2/build.py: images inlined as data-URIs. Assets are
read first from the in-repo `assets/` folder (committed, reproducible clones);
if a file is absent there, the legacy %TEMP% caches (v2assets /
warm-editorial-assets) and picture/ are used as fallbacks. Light-only edition
— one theme-color meta.
"""
import base64, os, tempfile

here = os.path.dirname(os.path.abspath(__file__))
repo_assets = os.path.join(here, "assets")
fallback_webp = os.path.join(tempfile.gettempdir(), "v2assets")
fallback_warm = os.path.join(tempfile.gettempdir(), "warm-editorial-assets")

def asset(name, *fallback_dirs):
    """First existing location for an asset: in-repo assets/, then fallbacks."""
    candidates = [os.path.join(repo_assets, name)] + [os.path.join(d, name) for d in fallback_dirs if d]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise SystemExit("missing asset: " + name + " (searched: " + ", ".join(candidates) + ")")

with open(os.path.join(here, "src.html"), encoding="utf-8") as f:
    src = f.read()

def data_uri(path):
    with open(path, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")

def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

def b64_text(path):
    """Base64 of a TEXT asset with normalized LF endings.

    core.autocrlf=true on Windows checks svg/css out with CRLF, CI Linux
    checkouts keep the committed LF — without normalizing here the built
    artifact differs between machines and CI's drift check can never
    reproduce it. Only for text files: never apply this to png/webp.
    """
    with open(path, "rb") as f:
        return base64.b64encode(f.read().replace(b"\r\n", b"\n")).decode("ascii")

IMG = lambda n: data_uri(asset(n, fallback_webp))

repl = {
    "{{IMG_COVER}}": IMG("cover.webp"),
    "{{IMG_CITATION}}": IMG("citation.webp"),
    "{{IMG_POSTER}}": IMG("poster.webp"),
    "{{IMG_HACKATHON}}": IMG("hackathon.webp"),
    "{{IMG_IBM_BPM}}": IMG("case-ibm-bpm.webp"),
    "{{IMG_FUND_1}}": IMG("case-fund-1.webp"),
    "{{IMG_FUND_2}}": IMG("case-fund-2.webp"),
    "{{IMG_FUND_3}}": IMG("case-fund-3.webp"),
    "{{IMG_LARKLINK}}": IMG("case-larklink.webp"),
    "{{IMG_NFTIFY_1}}": IMG("case-nftify-1.webp"),
    "{{IMG_NFTIFY_2}}": IMG("case-nftify-2.webp"),
    "{{IMG_MINIPOS}}": IMG("case-minipos.webp"),
    "{{IMG_FUTURE_1}}": IMG("case-future-1.webp"),
    "{{IMG_FUTURE_2}}": IMG("case-future-2.webp"),
    # thumbnails (assets/thumb-*.webp, 480px q80) for the case-index cards,
    # which render at max 7rem; full-size copies stay in the case pages only
    "{{THUMB_IBM_BPM}}": IMG("thumb-ibm-bpm.webp"),
    "{{THUMB_FUND_2}}": IMG("thumb-fund-2.webp"),
    "{{THUMB_LARKLINK}}": IMG("thumb-larklink.webp"),
    "{{THUMB_MINIPOS}}": IMG("thumb-minipos.webp"),
    "{{THUMB_NFTIFY_2}}": IMG("thumb-nftify-2.webp"),
    "{{THUMB_FUTURE_1}}": IMG("thumb-future-1.webp"),
    "{{LOGO_TCBS}}": IMG("logo-tcbs.webp"),
    "{{LOGO_EKOIOS}}": IMG("logo-ekoios.webp"),
    "{{LOGO_VTI}}": IMG("logo-vti.webp"),
}
for k, v in repl.items():
    assert k in src, k
    src = src.replace(k, v)
assert "{{IMG_" not in src and "{{THUMB_" not in src


icons = (
    '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,'
    + b64_text(asset("logo-mark-warm.svg", r"c:\Workspace\personal\picture")) + '">\n'
    '<link rel="alternate icon" type="image/png" sizes="32x32" href="data:image/png;base64,'
    + b64(asset("favicon-32.png", fallback_warm)) + '">\n'
    '<link rel="apple-touch-icon" href="data:image/png;base64,'
    + b64(asset("apple-touch-icon.png", fallback_warm)) + '">\n'
)

# Embedded fonts (Lora + Inter, latin/vietnamese/latin-ext woff2 subsets) — the
# standalone file renders offline, no Google Fonts request at runtime.
fonts_path = asset("fonts-inline.css", r"c:\Workspace\personal\picture")
fonts_inline = ""
if os.path.exists(fonts_path):
    fonts_inline = '<style>\n' + open(fonts_path, encoding="utf-8", newline="").read() \
        .replace("\r\n", "\n") + '\n</style>\n'

# swap the Google Fonts links for the embedded @font-face block
font_links = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:ital,wght@0,500;0,600;0,700&display=swap">'
)
assert font_links in src, "google fonts link block missing"
assert "data:font/woff2" in fonts_inline, "fonts-inline.css missing or stale — refresh assets/fonts-inline.css"
src = src.replace(font_links, "")
assert "fonts.googleapis" not in src

# Favicon propagation for hosts that wrap the page inside an iframe (Google Apps
# Script /exec): browsers take the tab favicon from the TOP document, and GAS's
# wrapper has its own Google icon. If the browser allows same-origin access to
# the parent, we copy our icon link up there; otherwise this is a silent no-op.
favicon_propagate = (
    "<script>(function(){try{"
    "var w=(window.parent&&window.parent!==window)?window.parent:window;"
    "var f=function(){try{"
    "var src=document.querySelector(\"link[rel='icon']\");if(!src)return;"
    "var d=(w.document&&w.document.head)?w:null;if(!d)return;"
    "var old=d.document.querySelectorAll('link[rel=\"icon\"]');"
    "for(var i=old.length-1;i>=0;i--)old[i].parentNode.removeChild(old[i]);"
    "var l=d.document.createElement('link');l.rel='icon';l.type='image/svg+xml';l.href=src.href;"
    "d.document.head.appendChild(l);"
    "}catch(e){}};"
    "if(w.document.readyState!=='loading'){f();}else{w.addEventListener('load',f);}"
    "}catch(e){}})();</script>"
)

standalone = (
    "<!doctype html>\n<html lang=\"en\">\n<head>\n"
    "<meta charset=\"utf-8\">\n"
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
    "<meta name=\"theme-color\" content=\"#f8f7f4\">\n"
    "<meta name=\"description\" content=\"Ninh Quang Thanh's business analysis portfolio, with work in securities, process automation, and blockchain products.\">\n"
    + icons
    + favicon_propagate
    + fonts_inline +
    "<title>Ninh Quang Thành — Business Analyst Portfolio</title>\n"
    "</head>\n<body data-initial-route=\"profile\">\n" + src + "\n</body>\n</html>\n"
)
final = os.path.join(here, "Index.html")
with open(final, "w", encoding="utf-8", newline="\n") as f:
    f.write(standalone)

print("page src   :", round(os.path.getsize(os.path.join(here, "src.html"))/1024), "KB")
print("Index.html :", round(os.path.getsize(final)/1024), "KB")
