"""Write one author's citation metadata locally. The script never publishes."""

import argparse, json, datetime, re
from pathlib import Path
from html import escape

root = Path(__file__).resolve().parents[1]
title = "Vintage Guard: Minimum Joint Updates for Top-k Model Comparisons under GDP Revisions"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for a in ("given", "family", "owner"):
        p.add_argument("--" + a, required=True)
    p.add_argument("--repo", default="AI-for-Economics")
    p.add_argument("--affiliation")
    p.add_argument("--orcid")
    p.add_argument("--date", default=datetime.date.today().isoformat())
    p.add_argument("--version", default="0.3.0")
    p.add_argument("--out", type=Path, default=root)
    a = p.parse_args()
    for k in [a.given, a.family, a.owner, a.repo]:
        if not k.strip():
            p.error("Names cannot be empty")
    if not all(re.fullmatch("[a-zA-Z0-9_.-]+", x) for x in [a.owner, a.repo]):
        p.error("Check GitHub path")
    if a.orcid and not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[0-9X]", a.orcid):
        p.error("Use a bare ORCID")
    if a.orcid:
        raw = a.orcid.replace("-", "")
        residue = 0
        for digit in raw[:15]:
            residue = 2 * (residue + int(digit)) % 11
        if raw[-1] != "0123456789X"[(12 - residue) % 11]:
            p.error("ORCID checksum error")
    if (
        not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?", a.owner)
        or "--" in a.owner
    ):
        p.error("Check GitHub account name")
    if a.repo in (".", "..") or len(a.repo) > 100:
        p.error("Check repository name")
    datetime.date.fromisoformat(a.date)
    url = f"https://github.com/{a.owner}/{a.repo}"
    desc = (root / "docs" / "description.txt").read_text().strip()
    author = {"family-names": a.family, "given-names": a.given}
    creator = {"name": a.family + ", " + a.given}
    if a.affiliation:
        creator["affiliation"] = author["affiliation"] = a.affiliation
    if a.orcid:
        creator["orcid"] = a.orcid
        author["orcid"] = "https://orcid.org/" + a.orcid
    keywords = [
        "GDP revisions",
        "forecast evaluation",
        "machine learning",
        "interval multicover",
        "batch scheduling",
        "formal verification",
        "Lean 4",
        "SDG 8",
    ]
    cff = {
        "cff-version": "1.2.0",
        "message": "Please cite the archived version used for your analysis.",
        "type": "software",
        "title": title,
        "version": a.version,
        "date-released": a.date,
        "authors": [author],
        "repository-code": url,
        "abstract": desc,
        "keywords": keywords,
        "license": "MIT",
    }
    zen = {
        "title": title,
        "upload_type": "software",
        "version": a.version,
        "access_right": "open",
        "license": "mit",
        "creators": [creator],
        "description": "<p>" + escape(desc).replace("\n\n", "</p><p>") + "</p>",
        "keywords": keywords,
        "language": "eng",
    }
    a.out.mkdir(exist_ok=True, parents=True)
    # Standard block style keeps both citation consumers and CLI validators happy.
    pairs = [(a.out / "CITATION.cff", cff), (a.out / ".zenodo.json", zen)]
    if any(p.exists() for p, x in pairs):
        raise SystemExit("Metadata exists. Choose --out local/review, then compare.")

    def scalar(x):
        return json.dumps(x, ensure_ascii=False)

    lines = []
    for key, val in cff.items():
        if key == "authors":
            lines.append("authors:")
            for i, (k, v) in enumerate(author.items()):
                lines.append(("  - " if i == 0 else "    ") + k + ": " + scalar(v))
        elif key == "keywords":
            lines.append("keywords:")
            lines.extend("  - " + scalar(v) for v in val)
        else:
            lines.append(key + ": " + scalar(val))
    pairs[0][0].write_text("\n".join(lines) + "\n", encoding="utf8")
    pairs[1][0].write_text(json.dumps(zen, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
