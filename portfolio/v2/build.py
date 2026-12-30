import base64, os, re, tempfile

v2 = r"c:\Workspace\personal\portfolio\v2"
assets = os.path.join(tempfile.gettempdir(), "v2assets")

with open(os.path.join(v2, "src.html"), encoding="utf-8") as f:
    src = f.read()

def data_uri(path):
    with open(path, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")

repl = {
    "{{IMG_COVER}}": data_uri(os.path.join(assets, "cover.webp")),
    "{{IMG_CITATION}}": data_uri(os.path.join(assets, "citation.webp")),
    "{{IMG_POSTER}}": data_uri(os.path.join(assets, "poster.webp")),
    "{{IMG_HACKATHON}}": data_uri(os.path.join(assets, "hackathon.webp")),
    "{{IMG_IBM_BPM}}": data_uri(os.path.join(assets, "case-ibm-bpm.webp")),
    "{{IMG_FUND_1}}": data_uri(os.path.join(assets, "case-fund-1.webp")),
    "{{IMG_FUND_2}}": data_uri(os.path.join(assets, "case-fund-2.webp")),
    "{{IMG_FUND_3}}": data_uri(os.path.join(assets, "case-fund-3.webp")),
    "{{IMG_LARKLINK}}": data_uri(os.path.join(assets, "case-larklink.webp")),
    "{{IMG_NFTIFY_1}}": data_uri(os.path.join(assets, "case-nftify-1.webp")),
    "{{IMG_NFTIFY_2}}": data_uri(os.path.join(assets, "case-nftify-2.webp")),
    "{{IMG_MINIPOS}}": data_uri(os.path.join(assets, "case-minipos.webp")),
    "{{IMG_FUTURE_1}}": data_uri(os.path.join(assets, "case-future-1.webp")),
    "{{IMG_FUTURE_2}}": data_uri(os.path.join(assets, "case-future-2.webp")),
    "{{IMG_ADLC}}": data_uri(os.path.join(assets, "adlc-diagram.webp")),
    "{{LOGO_TCBS}}": data_uri(os.path.join(assets, "logo-tcbs.webp")),
    "{{LOGO_EKOIOS}}": data_uri(os.path.join(assets, "logo-ekoios.webp")),
    "{{LOGO_VTI}}": data_uri(os.path.join(assets, "logo-vti.webp")),
}
for k, v in repl.items():
    assert k in src, k
    src = src.replace(k, v)
assert "{{IMG_" not in src

part = os.path.join(v2, "page.part.html")
with open(part, "w", encoding="utf-8", newline="\n") as f:
    f.write(src)

def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

icons = (
    '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,'
    + b64(r"c:\Workspace\personal\picture\logo-mark.svg") + '">\n'
    '<link rel="alternate icon" type="image/png" sizes="32x32" href="data:image/png;base64,'
    + b64(os.path.join(assets, "favicon-32.png")) + '">\n'
    '<link rel="apple-touch-icon" href="data:image/png;base64,'
    + b64(os.path.join(assets, "apple-touch-icon.png")) + '">\n'
)

standalone = (
    "<!doctype html>\n<html lang=\"en\">\n<head>\n"
    "<meta charset=\"utf-8\">\n"
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
    "<meta name=\"theme-color\" media=\"(prefers-color-scheme: light)\" content=\"#f8f7f4\">\n"
    "<meta name=\"theme-color\" media=\"(prefers-color-scheme: dark)\" content=\"#1b1815\">\n"
    "<meta name=\"description\" content=\"Ninh Quang Thanh's business analysis portfolio, with work in securities, process automation, and blockchain products.\">\n"
    + icons +
    "<title>Ninh Quang Thành — Business Analyst Portfolio</title>\n"
    "</head>\n<body data-initial-route=\"profile\">\n" + src + "\n</body>\n</html>\n"
)
final = os.path.join(v2, "Index.html")
with open(final, "w", encoding="utf-8", newline="\n") as f:
    f.write(standalone)

print("page.part.html :", round(os.path.getsize(part)/1024), "KB")
print("Index.html     :", round(os.path.getsize(final)/1024), "KB")
print("original       :", round(os.path.getsize(r"c:\Workspace\personal\portfolio\Index.html")/1024), "KB")
