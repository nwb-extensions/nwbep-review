#!/usr/bin/env python3
"""Helpers for the NWBEP review process (see REVIEW_PROCESS.md).

Subcommands:
  gdoc-to-md <doc-url-or-id> <out-dir>  Convert a Google Doc to proposal.md + figures/
  scaffold <issue>                      Start the review of a submitted NWBEP (label, Project, nwbep.yml)
  review-to-md                          Turn a review issue (GitHub Actions event) into a review file
  remind                                Ping reviewers whose review is due soon or overdue

The GitHub subcommands call the `gh` CLI and are meant to run in the workflows under .github/workflows/.
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TITLE_RE = re.compile(r"^\s*NWBEP(\d{3})\s*:\s*(.+?)\s*$")
REMIND_DAYS_BEFORE = 7


# --- Parsing helpers (pure, tested in test_nwbep.py) ---


def parse_title(title: str) -> tuple[str, str]:
    """'NWBEP005: Fiber Photometry' -> ('005', 'Fiber Photometry')."""
    m = TITLE_RE.match(title)
    if not m:
        raise ValueError(f"Issue title must look like 'NWBEP005: Title', got {title!r}")
    return m.group(1), m.group(2)


def form_field(body: str, label: str) -> str:
    """Value of an issue-form field, which GitHub renders as '### <label>\\n\\n<value>'."""
    m = re.search(rf"^###\s+{re.escape(label)}\s*$(.*?)(?=^###\s|\Z)", body, re.M | re.S)
    value = m.group(1).strip() if m else ""
    return "" if value == "_No response_" else value


def parse_pr_number(text: str) -> int:
    """'https://github.com/o/r/pull/12', '#12' or '12' -> 12."""
    m = re.search(r"/pull/(\d+)", text) or re.fullmatch(r"#?(\d+)", text.strip())
    if not m:
        raise ValueError(f"Cannot find a pull request number in {text!r}")
    return int(m.group(1))


def review_path(nwbep: str, login: str) -> str:
    return f"NWBEP{nwbep}/reviews/NWBEP{nwbep}-review-{login}.md"


def review_markdown(nwbep: str, title: str, login: str, issue_url: str, body: str) -> str:
    return (
        f"<!-- Generated from {issue_url} by the review-to-file workflow: edit the issue to update this file. -->\n"
        f"## Individual Review for NWBEP{nwbep}: {title}\n\n"
        f"- **Reviewer**: @{login}\n"
        f"- **Submitted via**: {issue_url}\n\n"
        f"{body.strip()}\n"
    )


def needs_reminder(today: dt.date, due: dt.date) -> bool:
    return today >= due - dt.timedelta(days=REMIND_DAYS_BEFORE)


def review_form_url(repo: str, nwbep: str) -> str:
    return f"https://github.com/{repo}/issues/new?template=nwbep_review.yaml&nwbep={nwbep}&title=NWBEP{nwbep}+review"


def reminder_text(repo: str, nwbep: str, due: dt.date, today: dt.date, pending: list[str]) -> str:
    when = "was due" if today > due else "is due"
    mentions = " ".join(f"@{p}" for p in pending)
    return (
        f"Reminder: the review of NWBEP{nwbep} {when} on {due.isoformat()}.\n\n"
        f"{mentions}: please leave your inline comments on the proposal PR and submit your review "
        f"with [the review form]({review_form_url(repo, nwbep)}). "
        "Let the TAB know here if you need more time."
    )


ABBREVIATIONS = {"e.g.", "i.e.", "et al.", "etc.", "vs.", "cf.", "Fig.", "Figs.", "Dr.", "Eq.", "No.", "approx."}
LIST_RE = re.compile(r"^([-*+]|\d+[.)])\s")
SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[(*_\"`])")


def split_sentences(md: str) -> str:
    """Put each sentence of a plain paragraph on its own line, so GitHub line comments target one sentence.

    shortcut: only top-level prose lines are split (lists, tables, headings, quotes, HTML and code are kept
    as they are) and abbreviations come from a fixed list; authors fix the rare bad split by hand.
    """
    out, in_code = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
        if in_code or not line or line[0] in " \t#|><!`" or LIST_RE.match(line):
            out.append(line)
            continue
        start, parts = 0, []
        for m in SENTENCE_END_RE.finditer(line):
            before = line[:m.start()]
            last_word = before.rsplit(" ", 1)[-1]
            if (
                last_word in ABBREVIATIONS
                or re.fullmatch(r"[A-Z]\.", last_word)  # initials, "J. Doe"
                or re.search(r"\d\.$", last_word)  # section numbers, "4.1. Proposed changes"
                or before.count("[") > before.count("]")  # inside link text
            ):
                continue
            parts.append(line[start:m.start()])
            start = m.end()
        parts.append(line[start:])
        out.extend(parts)
    return "\n".join(out)


def clean_pandoc_markdown(md: str, media_dir: str) -> str:
    """Point images at figures/, drop Google Docs' <u> link styling and split sentences."""
    md = md.replace(media_dir.rstrip("/") + "/", "figures/")
    md = re.sub(r"</?u>", "", md)
    return split_sentences(md)


# --- gh helpers ---


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def repo_name() -> str:
    return os.environ.get("GITHUB_REPOSITORY") or gh("repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner").strip()


def set_output(**values) -> None:
    """Expose values to later workflow steps (prints them when run locally)."""
    path = os.environ.get("GITHUB_OUTPUT")
    lines = "".join(f"{k}={v}\n" for k, v in values.items())
    if path:
        with open(path, "a") as f:
            f.write(lines)
    else:
        print(lines, end="")


def load_meta(nwbep: str) -> dict:
    import yaml  # only the GitHub subcommands need pyyaml

    path = REPO_ROOT / f"NWBEP{nwbep}" / "nwbep.yml"
    if not path.exists():
        raise SystemExit(f"{path.relative_to(REPO_ROOT)} does not exist: run the Scaffold NWBEP workflow first")
    return yaml.safe_load(path.read_text())


# --- Subcommands ---


def cmd_gdoc_to_md(args) -> None:
    m = re.search(r"/d/([A-Za-z0-9_-]+)", args.doc)
    doc_id = m.group(1) if m else args.doc
    out_dir = Path(args.out_dir)
    proposal = out_dir / "proposal.md"
    if proposal.exists() and not args.force:
        raise SystemExit(f"{proposal} already exists (use --force to overwrite)")
    if not shutil.which("pandoc"):
        raise SystemExit("pandoc is required: https://pandoc.org/installing.html")

    url = f"https://docs.google.com/document/d/{doc_id}/export?format=docx"
    with tempfile.TemporaryDirectory() as tmp:
        docx = Path(tmp) / "doc.docx"
        with urllib.request.urlopen(url) as resp:
            docx.write_bytes(resp.read())
        if not docx.read_bytes().startswith(b"PK"):  # a .docx is a zip; Google returns an HTML login page otherwise
            raise SystemExit("Download is not a .docx: share the doc as 'Anyone with the link can view' and retry")
        media = Path(tmp) / "media"
        md = subprocess.run(
            ["pandoc", "-f", "docx", "-t", "gfm", "--wrap=none", f"--extract-media={tmp}", str(docx)],
            check=True, capture_output=True, text=True,
        ).stdout
        figures = out_dir / "figures"
        figures.mkdir(parents=True, exist_ok=True)
        n_figures = 0
        if media.exists():
            for img in media.iterdir():
                shutil.copy2(img, figures / img.name)
                n_figures += 1
        proposal.write_text(clean_pandoc_markdown(md, str(media)))
    print(f"Wrote {proposal} and {n_figures} figure(s) in {figures}/. Review the result: tables and equations may need fixes.")


def cmd_scaffold(args) -> None:
    repo = repo_name()
    owner, repo_short = repo.split("/")
    issue = json.loads(gh("issue", "view", str(args.issue), "--repo", repo, "--json", "title,body,url"))
    nwbep, title = parse_title(issue["title"])
    pr = parse_pr_number(form_field(issue["body"], "Proposal PR"))
    poc = form_field(issue["body"], "Point of Contact GitHub handle").lstrip("@")
    meta_path = REPO_ROOT / f"NWBEP{nwbep}" / "nwbep.yml"
    if meta_path.exists():
        raise SystemExit(f"{meta_path.relative_to(REPO_ROOT)} already exists: NWBEP{nwbep} was already scaffolded")
    template = os.environ.get("TEMPLATE_PROJECT")
    if not template:
        raise SystemExit("Set the NWBEP_TEMPLATE_PROJECT repository variable to the template Project number")

    label = f"NWBEP{nwbep}"
    gh("label", "create", label, "--repo", repo, "--force", "--color", "1B3077", "--description", title)
    gh("issue", "edit", str(args.issue), "--repo", repo, "--add-label", label)
    gh("pr", "edit", str(pr), "--repo", repo, "--add-label", label)

    project = json.loads(gh("project", "copy", template, "--source-owner", owner, "--target-owner", owner,
                            "--title", f"NWBEP{nwbep}: {title}", "--format", "json"))["number"]
    gh("project", "link", str(project), "--owner", owner, "--repo", repo_short)
    for url in (issue["url"], f"https://github.com/{repo}/pull/{pr}"):
        gh("project", "item-add", str(project), "--owner", owner, "--url", url)

    meta_path.parent.mkdir(exist_ok=True)
    meta_path.write_text(
        f"""# Review metadata for NWBEP{nwbep}, read by the review workflows (see REVIEW_PROCESS.md).
number: "{nwbep}"
title: {json.dumps(title)}
tracking_issue: {args.issue}
proposal_pr: {pr}
project: {project}
point_of_contact: {poc or "null"}
shepherd: {os.environ.get("GITHUB_ACTOR", "null")}
# submitted -> in-review -> revision -> decision -> accepted | rejected. Reminders run only while in-review.
stage: submitted
# Review deadline (YYYY-MM-DD). Reminders start {REMIND_DAYS_BEFORE} days before.
review_due: null
# GitHub handles of the invited reviewers, without '@'.
reviewers: []
"""
    )
    set_output(nwbep=nwbep, title=title, project=project, pr=pr)
    print(f"Scaffolded NWBEP{nwbep}: label {label}, Project #{project}, {meta_path.relative_to(REPO_ROOT)}")


def cmd_review_to_md(args) -> None:
    repo = repo_name()
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    issue = event["issue"]
    number, login, body = issue["number"], issue["user"]["login"], issue["body"] or ""
    m = re.search(r"\d{1,3}", form_field(body, "NWBEP number"))
    nwbep = m.group(0).zfill(3) if m else None
    if not nwbep or not (REPO_ROOT / f"NWBEP{nwbep}" / "nwbep.yml").exists():
        gh("issue", "comment", str(number), "--repo", repo, "--body",
           "Could not match this review to an NWBEP under review: please edit the issue and set "
           "**NWBEP number** to the number of the proposal (e.g. `005`).")
        raise SystemExit(f"No NWBEP under review for {nwbep!r}")
    meta = load_meta(nwbep)

    path = review_path(nwbep, login)
    (REPO_ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (REPO_ROOT / path).write_text(review_markdown(nwbep, meta["title"], login, issue["html_url"], body))
    gh("issue", "edit", str(number), "--repo", repo, "--add-label", f"NWBEP{nwbep}")
    set_output(nwbep=nwbep, title=meta["title"], path=path, project=meta.get("project") or "")
    print(f"Wrote {path}")


def cmd_remind(args) -> None:
    import yaml

    repo = repo_name()
    today = dt.date.fromisoformat(os.environ["TODAY"]) if os.environ.get("TODAY") else dt.date.today()
    dry_run = os.environ.get("DRY_RUN", "").lower() in ("1", "true")
    for meta_path in sorted(REPO_ROOT.glob("NWBEP*/nwbep.yml")):
        meta = yaml.safe_load(meta_path.read_text())
        nwbep, due = meta["number"], meta.get("review_due")
        if meta.get("stage") != "in-review" or not due:
            continue
        due = due if isinstance(due, dt.date) else dt.date.fromisoformat(str(due))
        if not needs_reminder(today, due):
            continue
        pending = [
            r for r in meta.get("reviewers") or []
            if not json.loads(gh("issue", "list", "--repo", repo, "--state", "all", "--label", "review",
                                 "--label", f"NWBEP{nwbep}", "--author", r, "--json", "number"))
        ]
        if not pending:
            continue
        text = reminder_text(repo, nwbep, due, today, pending)
        if dry_run:
            print(f"--- would comment on #{meta['tracking_issue']} ---\n{text}\n")
        else:
            gh("issue", "comment", str(meta["tracking_issue"]), "--repo", repo, "--body", text)
            print(f"NWBEP{nwbep}: reminded {', '.join(pending)}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("gdoc-to-md", help="convert a Google Doc to proposal.md + figures/")
    p.add_argument("doc", help="Google Doc URL or ID (must be viewable by anyone with the link)")
    p.add_argument("out_dir", help="output folder, e.g. NWBEP005")
    p.add_argument("--force", action="store_true", help="overwrite an existing proposal.md")
    p.set_defaults(func=cmd_gdoc_to_md)
    p = sub.add_parser("scaffold", help="start the review of a submitted NWBEP")
    p.add_argument("issue", type=int, help="tracking (submission) issue number")
    p.set_defaults(func=cmd_scaffold)
    sub.add_parser("review-to-md", help="turn a review issue into a review file").set_defaults(func=cmd_review_to_md)
    sub.add_parser("remind", help="remind reviewers with pending reviews").set_defaults(func=cmd_remind)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
