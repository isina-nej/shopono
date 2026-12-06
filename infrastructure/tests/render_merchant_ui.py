"""Render actual merchant Jinja template into disposable, synthetic browser fixtures."""
import sys
from pathlib import Path
from jinja2 import DictLoader, select_autoescape
from jinja2.sandbox import SandboxedEnvironment

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "infrastructure/apps/commerce_merchant"
sys.path.insert(0, str(APP))
from commerce_merchant.policy import MERCHANT_SECTIONS

www = APP / "commerce_merchant/www"
# Minimal parent blocks, matching the pinned Frappe base; not a native runtime.
base = """<!doctype html><html lang="fa"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{margin:0}{{ css }}</style></head><body>
{% block banner %}legacy banner{% endblock %}{% block navbar %}legacy navbar{% endblock %}
{% block content %}{% endblock %}{% block footer %}legacy footer{% endblock %}
<script>{{ js }}</script></body></html>"""
env = SandboxedEnvironment(loader=DictLoader({
    "templates/base.html": base,
    "merchant": (www / "shopono-merchant.html").read_text(encoding="utf-8"),
}), autoescape=select_autoescape(default=True))
# CSS and JS are repository-owned source, not a record field.
from markupsafe import Markup
css = Markup((www / "shopono-merchant.css").read_text(encoding="utf-8"))
js = Markup((www / "shopono-merchant.js").read_text(encoding="utf-8"))
names = [["SKU-1", "<img src=x onerror=alert(1)>", "محصول نمونه"], ["ORDER-1"], ["CUSTOMER-1"], []]
sections = [{"title": title, "route": route, "recent": recent} for (_, title, route), recent in zip(MERCHANT_SECTIONS, names)]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for name, data in (("full", sections), ("restricted", sections[:1]), ("empty", [])):
    html = env.get_template("merchant").render(sections=data, css=css, js=js)
    (out / (name + ".html")).write_text(html, encoding="utf-8")
