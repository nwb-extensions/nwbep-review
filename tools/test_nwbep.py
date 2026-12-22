"""Self-checks for tools/nwbep.py. Run: python3 tools/test_nwbep.py"""

import datetime as dt

from nwbep import (
    clean_pandoc_markdown,
    form_field,
    needs_reminder,
    parse_pr_number,
    parse_title,
    reminder_text,
    review_markdown,
    review_path,
    split_sentences,
)

ISSUE_BODY = """### NWBEP number

005

### Affiliation

_No response_

### 1. Significance and impact

- [X] **Significance:** *Does it matter?*
- [ ] **Impact:** *Does it last?*
"""


def test_parse_title():
    assert parse_title("NWBEP005: Fiber Photometry") == ("005", "Fiber Photometry")
    assert parse_title("NWBEP010 :  Spaces ") == ("010", "Spaces")
    for bad in ("Fiber Photometry", "NWBEP5: Short", "NWBEP005"):
        try:
            parse_title(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")


def test_form_field():
    assert form_field(ISSUE_BODY, "NWBEP number") == "005"
    assert form_field(ISSUE_BODY, "Affiliation") == ""
    assert form_field(ISSUE_BODY, "Missing") == ""
    assert form_field(ISSUE_BODY, "1. Significance and impact").startswith("- [X] **Significance:**")


def test_parse_pr_number():
    assert parse_pr_number("https://github.com/nwb-extensions/nwbep-review/pull/12") == 12
    assert parse_pr_number("#12") == 12
    assert parse_pr_number(" 12 ") == 12
    try:
        parse_pr_number("https://docs.google.com/document/d/abc")
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a non-PR link")


def test_review_file():
    assert review_path("005", "jdoe") == "NWBEP005/reviews/NWBEP005-review-jdoe.md"
    md = review_markdown("005", "Fiber Photometry", "jdoe", "https://github.com/o/r/issues/3", ISSUE_BODY)
    assert "## Individual Review for NWBEP005: Fiber Photometry" in md
    assert "- **Reviewer**: @jdoe" in md
    assert "- [X] **Significance:**" in md


def test_reminders():
    due = dt.date(2027, 2, 15)
    assert not needs_reminder(dt.date(2027, 2, 7), due)
    assert needs_reminder(dt.date(2027, 2, 8), due)
    assert needs_reminder(dt.date(2027, 3, 1), due)
    text = reminder_text("o/r", "005", due, dt.date(2027, 3, 1), ["a", "b"])
    assert "was due on 2027-02-15" in text and "@a @b" in text
    assert "template=nwbep_review.yaml&nwbep=005" in text
    assert "is due" in reminder_text("o/r", "005", due, due, ["a"])


def test_split_sentences():
    md = "\n".join([
        "First sentence. Second one, e.g. this. Third by J. Doe et al. here! Fourth?",
        "See section 4.1. Proposed changes and [Fig. 1. The rig](x.png).",
        "- A list item. Kept whole.",
        "| A table. | Kept. |",
        "```",
        "Code here. Kept.",
        "```",
    ])
    assert split_sentences(md).split("\n") == [
        "First sentence.",
        "Second one, e.g. this.",
        "Third by J. Doe et al. here!",
        "Fourth?",
        "See section 4.1. Proposed changes and [Fig. 1. The rig](x.png).",
        "- A list item. Kept whole.",
        "| A table. | Kept. |",
        "```",
        "Code here. Kept.",
        "```",
    ]


def test_clean_pandoc_markdown():
    md = '<img src="/tmp/x/media/image1.png" style="width:6in" />\n\n![a](/tmp/x/media/image2.png)\n\n[<u>link</u>](u)'
    out = clean_pandoc_markdown(md, "/tmp/x/media")
    assert 'src="figures/image1.png"' in out and "(figures/image2.png)" in out
    assert "[link](u)" in out


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)} tests passed")
