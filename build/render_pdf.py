#!/usr/bin/env python3
"""Print Pandoc HTML using local MathJax SVG and WeasyPrint.

All images are embedded from the declared content directory. Script tags,
remote stylesheets and CSS imports are removed. The PDF resource loader accepts
only embedded data URLs. Dependency downloads occur during environment installation.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.metadata
import json
import mimetypes
import platform
import re
import subprocess
from pathlib import Path

from lxml import etree, html
from weasyprint import HTML, default_url_fetcher

PRINT_STYLE = """
@page { size: A4; margin: 16mm 14mm 18mm;
        @bottom-center { content: counter(page) ' / ' counter(pages); font-size: 8pt; } }
@media print {
  html, body { height: auto !important; }
  body { font-family: 'Liberation Sans', Arial, sans-serif !important;
         font-size: 10.5pt !important; line-height: 1.35; }
  h1, h2, h3, h4 { break-after: avoid; }
  figure { break-inside: avoid; }
  figure img { width: 100%; height: auto; max-height: 200mm; object-fit: contain; }
  table { table-layout: fixed; width: 100%; font-size: 8.5pt; }
  th, td { overflow-wrap: break-word !important; word-break: normal !important;
           vertical-align: top; padding: 4px; }
  tr { break-inside: avoid; }
  thead { display: table-header-group; }
  pre { white-space: pre-wrap; overflow-wrap: anywhere; }
  p, li { orphans: 2; widows: 2; }
  img.local-math { max-width: 100%; vertical-align: middle; }
  .math.display { display: block; text-align: center; margin: 0.7em 0; }
  .math.display { overflow: visible !important; }
}
"""


def standalone_document(source: Path, image_root: Path, node: str) -> tuple[bytes, dict]:
    document = html.fromstring(source.read_bytes())
    for element in document.xpath("//script | //iframe | //link"):
        element.getparent().remove(element)
    for style in document.xpath("//style"):
        style.text = re.sub(r"@import\s+[^;]+;", "", style.text or "")
    image_count = 0
    for image in document.xpath("//img[@src]"):
        src = image.attrib["src"]
        if src.startswith("data:"):
            continue
        path = (image_root / src).resolve()
        if not path.is_relative_to(image_root.resolve()) or not path.is_file():
            raise ValueError(f"Image must exist within the content directory: {src}")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        image.attrib["src"] = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
        image_count += 1
    for table in document.xpath("//table"):
        headers = [" ".join(e.itertext()).strip().lower() for e in table.xpath(".//thead/tr[1]/th")]
        wide = next((i for i, name in enumerate(headers) if "pathway" in name or name in {"script", "file", "predicate", "method", "arm"}), None)
        if wide is not None and len(headers) >= 4:
            for old in table.findall("colgroup"):
                table.remove(old)
            group = etree.Element("colgroup")
            name_width = 40
            for i in range(len(headers)):
                col = etree.SubElement(group, "col")
                col.attrib["style"] = f"width:{name_width if i == wide else (100-name_width)/(len(headers)-1):.4f}%"
            table.insert(0, group)
        following = table.getnext()
        if following is not None and following.tag == "p" and re.match(
            r"Table\s+[A-Za-z0-9.]+\.", " ".join(following.itertext()).strip()
        ):
            table.attrib["style"] = table.get("style", "") + ";break-after:avoid;"
            following.attrib["style"] = following.get("style", "") + ";break-before:avoid;"
    head = document.find("head")
    if head is None:
        head = etree.Element("head")
        document.insert(0, head)
    style = etree.SubElement(head, "style")
    style.text = PRINT_STYLE
    math_count = len(document.xpath("//*[local-name()='math']"))
    if document.xpath("//*[contains(concat(' ', normalize-space(@class), ' '), ' math ')]") and not math_count:
        raise ValueError("Expected native MathML; build HTML with Pandoc --mathml first")
    expressions = document.xpath("//*[local-name()='math']")
    if expressions:
        payload = [{"mathml": etree.tostring(element, encoding="unicode", with_tail=False),
                    "display": element.get("display") == "block"}
                   for element in expressions]
        conversion = subprocess.run(
            [node, str(Path(__file__).with_name("mathml_to_svg.cjs"))],
            input=json.dumps(payload), capture_output=True, text=True, check=True,
        )
        svgs = json.loads(conversion.stdout)
        if len(svgs) != len(expressions):
            raise RuntimeError("Equation conversion changed the expression count")
        for expression, svg in zip(expressions, svgs):
            svg_element = etree.fromstring(svg.encode())
            replacement = etree.Element("img")
            replacement.set("class", "local-math")
            replacement.set("src", "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode())
            replacement.set("alt", " ".join(expression.itertext()))
            replacement.set("style", f"width:{svg_element.get('width')};height:{svg_element.get('height')};" + svg_element.get("style", ""))
            replacement.tail = expression.tail
            expression.getparent().replace(expression, replacement)
    return html.tostring(document, encoding="utf-8", doctype="<!DOCTYPE html>"), {
        "embedded_figures": image_count, "locally_rendered_equations": math_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--image-root", type=Path, required=True)
    parser.add_argument("--standalone-html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--node", default="node", help="Node.js executable for local MathJax conversion")
    args = parser.parse_args()
    document, audit = standalone_document(args.html, args.image_root, args.node)
    args.standalone_html.write_bytes(document)
    blocked = []
    def embedded_resource(url, *fetch_args, **fetch_kwargs):
        if not url.startswith("data:"):
            blocked.append(url)
            raise ValueError("PDF resources must be embedded data URLs")
        return default_url_fetcher(url, *fetch_args, **fetch_kwargs)
    rendered = HTML(string=document.decode("utf-8"), url_fetcher=embedded_resource).render()
    if blocked:
        raise RuntimeError("The PDF attempted to load a nonembedded resource")
    rendered.write_pdf(args.output)
    source_files = sorted(args.image_root.glob("[0-9]*.md")) + [
        args.image_root / "metadata.yaml", args.image_root / "manual-references.json",
    ] + sorted((args.image_root / "images").glob("*"))
    source_manifest = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                       for path in source_files if path.is_file()}
    audit.update({"weasyprint_version": importlib.metadata.version("weasyprint"),
                  "pydyf_version": importlib.metadata.version("pydyf"),
                  "lxml_version": importlib.metadata.version("lxml"),
                  "node_version": subprocess.check_output([args.node, "--version"], text=True).strip(),
                  "mathjax_version": json.loads(Path(__file__).with_name("package.json").read_text())["dependencies"]["mathjax-full"],
                  "python_version": platform.python_version(),
                  "manubot_version": importlib.metadata.version("manubot"),
                  "pandoc_version": subprocess.check_output(["pandoc", "--version"], text=True).splitlines()[0],
                  "page_count": len(rendered.pages),
                  "source_manifest": source_manifest,
                  "source_manifest_sha256": hashlib.sha256(json.dumps(source_manifest, sort_keys=True).encode()).hexdigest(),
                  "source_html_sha256": hashlib.sha256(args.html.read_bytes()).hexdigest(),
                  "standalone_html_sha256": hashlib.sha256(document).hexdigest(),
                  "pdf_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
                  "network_requests_blocked": blocked,
                  "network_mode": "local MathJax; PDF loader accepts embedded data URLs only"})
    args.output.with_suffix(".render.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
