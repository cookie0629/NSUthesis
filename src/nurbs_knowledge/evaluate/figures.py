"""Deterministic SVG figures from saved metrics and a labeled pool."""
from __future__ import annotations

import statistics
from pathlib import Path
from xml.sax.saxutils import escape

from nurbs_knowledge.evaluate.workflow import METHODS


def _svg(title: str, body: str, width: int = 900, height: int = 420) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">\n'
            '<rect width="100%" height="100%" fill="white"/>\n'
            f'<text x="45" y="38" font-family="Arial" font-size="22" fill="#17212b">{escape(title)}</text>\n'
            f'{body}</svg>\n')


def render_figures(metrics: dict, directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    bars = []
    for i, method in enumerate(METHODS):
        value = metrics["macro"][method]["ndcg_at_10"]
        if value is None:
            continue
        x = 75 + i * 130
        height = 260 * value
        bars.append(f'<rect x="{x}" y="{340-height:.2f}" width="74" height="{height:.2f}" fill="#2563a6"/>')
        bars.append(f'<text x="{x+37}" y="365" text-anchor="middle" font-family="Arial" font-size="15">{escape(method)}</text>')
        bars.append(f'<text x="{x+37}" y="{330-height:.2f}" text-anchor="middle" font-family="Arial" font-size="13">{value:.3f}</text>')
    bars.append('<line x1="55" y1="340" x2="850" y2="340" stroke="#555"/>')
    bars.append('<text x="55" y="396" font-family="Arial" font-size="12" fill="#555">nDCG@10; graded labels in the blinded pool</text>')
    first = directory / "ndcg_at_10.svg"
    first.write_text(_svg("nDCG@10 by retrieval method", "\n".join(bars)), encoding="utf-8")

    categories = sorted({row["category"] for row in metrics["paired_htr_minus_h"]})
    body = ['<line x1="75" y1="210" x2="850" y2="210" stroke="#555"/>']
    scale = 160
    for i, category in enumerate(categories):
        values = [row["ndcg_at_10_difference"] for row in metrics["paired_htr_minus_h"] if row["category"] == category]
        mean = statistics.mean(values)
        x = 100 + i * 155
        y = 210 - mean * scale
        body.append(f'<rect x="{x}" y="{min(210,y):.2f}" width="90" height="{abs(mean*scale):.2f}" fill="{("#1b8a6b" if mean >= 0 else "#b94d3c")}"/>')
        body.append(f'<text x="{x+45}" y="{180 if mean >= 0 else 240}" text-anchor="middle" font-family="Arial" font-size="13">{mean:+.3f}</text>')
        body.append(f'<text x="{x+45}" y="380" text-anchor="middle" font-family="Arial" font-size="11">{escape(category.replace("_", " "))}</text>')
    body.append('<text x="75" y="402" font-family="Arial" font-size="12" fill="#555">Mean paired nDCG@10 difference; H+T+R minus H</text>')
    second = directory / "paired_ndcg_by_category.svg"
    second.write_text(_svg("Ontology additions versus H", "\n".join(body)), encoding="utf-8")
    return [first, second]
