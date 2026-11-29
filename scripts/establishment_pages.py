"""Publish source-linked CFIA establishment numbers alongside product records."""
from collections import defaultdict
from html import escape
import json
from pathlib import Path


def publish_establishments(root, publish):
    data = json.loads((Path(root) / "web/data/establishments.json").read_text(encoding="utf-8"))
    groups = defaultdict(list)
    for row in data["records"]:
        groups[row["slug"]].append(row)
    source = escape(data["source"], quote=True)
    retrieved = escape(data["retrieved"])
    entries = []
    for slug, rows in sorted(groups.items()):
        number = rows[0]["number"]
        title = f"Canadian meat establishment {number}"
        pieces = []
        for row in rows:
            details = [("Licence holder", row["licensee"]), ("Operating name", row["operator"]), ("Address", row["address"]), ("Municipality", row["city"]), ("Province", row["province"]), ("Record last updated by CFIA", row["source_updated"])]
            facts = "".join(f'<dt>{escape(label)}</dt><dd>{escape(value)}</dd>' for label, value in details if value)
            pieces.append(f'<section><h2>{escape(row["operator"] or row["licensee"] or "Establishment")}</h2><dl class="facts">{facts}</dl></section>')
        body = f'<p>CFIA lists establishment number <strong>{escape(number)}</strong> for the following operator record(s). Snapshot retrieved {retrieved}.</p>' + ''.join(pieces)
        body += '<p>The establishment number identifies a facility in this federal list. The number alone does not establish where an animal was raised or the origin of every ingredient.</p>'
        body += f'<p><a href="{source}">Search the current CFIA list</a> · <a href="../">Find another establishment</a> · <a href="../../records/label-guide/">Read Canadian origin-label definitions</a></p>'
        publish(f'establishments/{slug}/', title, title, f"CFIA establishment {number}, its listed operator and location.", body)
        entries.append((slug, number, rows[0]["operator"] or rows[0]["licensee"]))
    links = ''.join(f'<li><a href="./{escape(slug, quote=True)}/">{escape(number)} · {escape(name)}</a></li>' for slug, number, name in entries)
    body = f'''<p>Look for the establishment number in the Canadian inspection mark on a meat package. CFIA’s list identifies the establishment and its licensed operator. Retrieved {retrieved}; check the source for current information.</p><label for="est-query">Number, business or city <input id="est-query" type="search" value="051"></label><p id="est-count" role="status">Loading the establishment list…</p><ul id="est-results"></ul><h2>Browse all numbers</h2><ul>{links}</ul><p>The number identifies an establishment. It does not, by itself, identify where the animal was raised.</p><p>Source: <a href="{source}">Canadian Food Inspection Agency list of federally registered meat establishments</a>, Open Government Licence – Canada.</p>'''
    publish('establishments/', 'Canadian meat establishment number lookup', 'Find a meat establishment number', 'Search Canadian meat establishment numbers, operators and cities using CFIA data.', body)
    return len(entries)
