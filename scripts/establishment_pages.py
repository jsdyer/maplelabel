"""Publish source-linked CFIA establishment numbers alongside product records."""
from collections import defaultdict
from html import escape
import json
from pathlib import Path


def related_numbers(rows, by_holder, by_city):
    """Group current numbers by literal directory fields, without inferring ownership."""
    slug = rows[0]["slug"]
    parts = []
    for title, index, keys in (
        ("Same licence holder name", by_holder, {r["licensee"] for r in rows}),
        ("Same municipality and province", by_city, {(r["city"], r["province"]) for r in rows}),
    ):
        matches = {r["slug"]: r for key in keys for r in index.get(key, []) if r["slug"] != slug}
        if not matches:
            continue
        links = []
        for other, row in sorted(matches.items()):
            place = ", ".join(v for v in (row["city"], row["province"]) if v)
            text = " · ".join(v for v in (row["number"], row["operator"] or row["licensee"], place) if v)
            links.append(f'<li><a href="../{escape(other)}/">{escape(text)}</a></li>')
        parts.append(f'<details><summary>{title} · {len(matches)}</summary><ul>{"".join(links)}</ul></details>')
    if not parts:
        return ""
    return ('<section class="neighbours"><h2>Other establishment numbers</h2>'
            '<p>These entries share the exact licence holder name or municipality and province in the saved list. '
            'A match alone cannot tell you which facilities handled a product.</p>' + ''.join(parts) + '</section>')


def publish_establishments(root, publish):
    data = json.loads((Path(root) / "web/data/establishments.json").read_text(encoding="utf-8"))
    groups = defaultdict(list)
    by_holder, by_city = defaultdict(list), defaultdict(list)
    for row in data["records"]:
        if row["licensee"]:
            by_holder[row["licensee"]].append(row)
        if row["city"] and row["province"]:
            by_city[row["city"], row["province"]].append(row)
    for row in data["records"] + data.get("earlier", []):
        groups[row["slug"]].append(row)
    source = escape(data["source"], quote=True)
    retrieved = escape(data["retrieved"])
    entries = []
    for slug, rows in sorted(groups.items()):
        number = rows[0]["number"]
        heading = f"Meat establishment {number}"
        first = rows[0]
        name = first["operator"] or first["licensee"]
        place = ", ".join(s for s in (first["city"], first["province"]) if s)
        label = " · ".join(s for s in (name, place) if s)
        if len(rows) == 1 and label:
            title = f"CFIA {number} · {label}"
            description = f"Canadian meat inspection mark {number} identifies {label.replace(' · ', ', ')} in the CFIA directory. Check the listed address and licence holder."
        else:
            title = f"Canadian meat establishment {number}"
            description = f"Look up the operators and addresses listed for Canadian meat inspection mark {number}."
        if first.get("last_seen"):
            title = f"Historical CFIA listing · {number}"
            description = f"Earlier listing from {first['last_seen']}. Number {number} is absent from the {data['retrieved']} snapshot. Check CFIA for its current status."
        pieces = []
        for row in rows:
            details = [("Licence holder", row["licensee"]), ("Operating name", row["operator"]), ("Address", row["address"]), ("Municipality", row["city"]), ("Province", row["province"]), ("Record last updated by CFIA", row["source_updated"])]
            facts = "".join(f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>' for label, value in details if value)
            pieces.append(f'<section><h2>{escape(row["operator"] or row["licensee"] or "Establishment")}</h2><dl class="facts">{facts}</dl></section>')
        body = f'<p>Canadian Food Inspection Agency directory retrieved {retrieved} · Open Government Licence – Canada.</p>' + ''.join(pieces)
        body += '<p>The establishment number identifies a facility in this federal list. The number alone does not establish where an animal was raised or the origin of every ingredient.</p>'
        body += f'<p><a href="{source}">Search the current CFIA list</a> · <a href="../">Find another establishment</a> · <a href="../../records/label-guide/">Read Canadian origin-label definitions</a></p>'
        if not first.get("last_seen"):
            body += related_numbers(rows, by_holder, by_city)
        body += ('<section><h2>Check another inspection mark</h2>'
                 '<label for="est-query">Number, company or city</label>'
                 '<input type="search" id="est-query" placeholder="Try EST. 051 or Laval" autocomplete="off">'
                 '<p id="est-count" role="status">Use the full directory link above to browse all numbers.</p>'
                 '<ul id="est-results" data-inline></ul></section>')
        publish(f'establishments/{slug}/', title, heading, description, body)
        entries.append((slug, number, name + (" (earlier listing)" if first.get("last_seen") else "")))
    links = ''.join(f'<li><a href="./{escape(slug, quote=True)}/">{escape(number)} · {escape(name)}</a></li>' for slug, number, name in entries)
    body = f'''<p>Look for the establishment number in the Canadian inspection mark on a meat package. CFIA’s list identifies the establishment and its licensed operator. Retrieved {retrieved}. Check the source for current information.</p><label for="est-query">Number, business or city <input id="est-query" type="search" placeholder="Try EST. 051, Montpak or Laval"></label><p id="est-count" role="status">Browse the full list below.</p><ul id="est-results"></ul><h2>Browse all numbers</h2><ul>{links}</ul><p>The number identifies an establishment. It does not, by itself, identify where the animal was raised.</p><p>Source: <a href="{source}">Canadian Food Inspection Agency list of federally registered meat establishments</a>, Open Government Licence – Canada.</p>'''
    publish('establishments/', 'Canadian meat establishment number lookup', 'Find a meat establishment number', 'Search Canadian meat establishment numbers, operators and cities using CFIA data.', body)
    return len(entries)
