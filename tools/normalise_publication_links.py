#!/usr/bin/env python3
"""Build source buttons for both static pages and catalogue dialogs."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("Zenodo", "Apple Books", "Google Play Books", "Google Scholar", "ORCID", "Journal")


def safe_url(url, hosts):
    if not isinstance(url, str) or not url.startswith("https://"):
        return ""
    parsed = urlsplit(url)
    return url if parsed.hostname in hosts and not parsed.username and not parsed.password else ""


def zenodo_record(url):
    url = safe_url(url, {"zenodo.org", "www.zenodo.org", "doi.org"})
    if not url:
        return ""
    p = urlsplit(url)
    if p.hostname in ("zenodo.org", "www.zenodo.org") and p.path.startswith("/records/"):
        identifier = p.path.removeprefix("/records/").strip("/")
        if identifier.isdigit():
            return "https://zenodo.org/records/" + identifier
    if p.hostname == "doi.org" and p.path.startswith("/10.5281/zenodo."):
        identifier = p.path.removeprefix("/10.5281/zenodo.")
        if identifier.isdigit():
            return "https://doi.org" + p.path
    return ""


def standard_links(pub, site):
    # journalUrl takes precedence when a paper also has a repository copy.
    journal = pub.get("journalUrl", "")
    doi = pub.get("doi") if pub.get("doiStatus", "active") == "active" else None
    if not journal and doi and doi.startswith("10.") and not doi.startswith("10.5281/zenodo."):
        journal = "https://doi.org/" + doi
    if journal and not safe_url(journal, {urlsplit(journal).hostname} - {None}):
        raise ValueError("Invalid journalUrl for " + pub["slug"])
    candidates = [pub.get("zenodoUrl"), pub.get("readUrl"), "https://doi.org/" + (doi or "")]
    candidates.extend(x.get("url") for x in pub.get("links", []) if x["label"] == "Zenodo")
    zenodo = next((url for value in candidates if (url := zenodo_record(value))), "")
    destinations = []
    if pub["status"] != "published":
        journal = zenodo = ""
    if journal:
        destinations.append(("Journal", journal, "record"))
    elif zenodo:
        destinations.extend([
            ("Apple Books", safe_url(site["appleBooksAuthor"], {"books.apple.com"}), "author"),
            ("Google Play Books", safe_url(site["googlePlayBooksAuthor"], {"play.google.com", "books.google.com", "dkk.hqici.com"}), "author"),
            ("Zenodo", zenodo, "record"),
        ])
    destinations.extend([
        ("Google Scholar", safe_url(site["scholar"], {"scholar.google.com"}), "author"),
        ("ORCID", safe_url(site["orcid"], {"orcid.org"}), "author"),
    ])
    if any(not url for _, url, _ in destinations):
        raise ValueError("Invalid author profile in data/site.json")
    links = [{"label": label, "url": url, "scope": scope}
             for label, url, scope in destinations]
    # Preserve other legitimate outbound links, without duplicating the standard buttons.
    for existing in pub.get("links", []):
        if existing.get("label") not in LABELS and str(existing.get("url", "")).startswith("https://"):
            links.append(existing)
    return links


def run():
    site = json.loads((ROOT / "data/site.json").read_text("utf-8"))
    data = ROOT / "data/publications.json"
    publications = json.loads(data.read_text("utf-8"))
    updated = 0
    for pub in publications:
        links = standard_links(pub, site)
        if links != pub.get("links", []):
            pub["links"] = links
            updated += 1
    if updated:
        data.write_text(json.dumps(publications, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    published = [p for p in publications if p["status"] == "published"]
    for p in published:
        labels = [x["label"] for x in p["links"]]
        assert labels.count("Google Scholar") == labels.count("ORCID") == 1
        assert labels.count("Apple Books") == labels.count("Google Play Books") == labels.count("Zenodo")
        assert not ("Journal" in labels and "Zenodo" in labels)
    print(f"Publication sources: {len(published)} published works, {updated} updated entries")


if __name__ == "__main__":
    run()
