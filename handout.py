"""Build the English evidence guide and limitations register from data.json."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SECTIONS = (
    (1, 5, "A request from start to finish"),
    (6, 8, "Layer maps"),
    (9, 32, "Six core systems"),
    (33, 43, "Eight related approaches"),
    (44, 48, "What the evidence can establish"),
    (49, 52, "Appendix A · Unpublished Relay R6 experiments"),
    (53, 63, "Appendix B · Eleven background papers"),
)


def table(rows):
    """Build a GitHub Markdown table, preserving literal bars inside cells."""
    def cell(x):
        return str(x).replace("|", r"\|").replace("\n", " ")

    lines = ["| " + " | ".join(map(cell, row)) + " |" for row in rows]
    lines.insert(1, "|" + " --- |" * len(rows[0]))
    return "\n".join(lines)


def source(refs, key):
    label, url = refs[key]
    return f"[{label}]({url})" if url else label


def slide_link(number, path=""):
    return f"[{number:02d}]({path}#slide-{number})"


def evidence_guide(deck, refs, index):
    parts = [
        "# Agent serving · Evidence by slide",
        "The lecture follows decisions in the order an agent encounters them. "
        "This guide follows the reference slides. Each entry identifies the origin "
        "of the example or result, then gives the reasoning and a source location.",
        "A teaching example uses stated assumptions to illustrate a rule. "
        "A study may use simulation, trace replay, hardware measurements or an "
        "analytical estimate. Compare results only within the stated setting.",
        "[Watch the lecture](https://selfserving.streamlit.app/) · "
        "[Transcript](transcript.md) · [Reference PDF](MSRA26.pdf) · "
        "[Limitations and tests](limitations.md)",
        "## Reading guide",
        table([["Slides", "Topic"]] + [
            [f"{slide_link(a)}–{slide_link(b)}", topic]
            for a, b, topic in SECTIONS
        ]),
        "Use the layer maps to find a decision. "
        f"Slide {slide_link(6)} covers the main systems, "
        f"{slide_link(7)} covers the supporting techniques and "
        f"{slide_link(8)} links ideas from earlier research to serving.",
    ]
    if "Relay R14" in index:
        parts.append(
            f"[Relay R14 follow-up experiments](limitations.md#method-{index['Relay R14']}) "
            "use a different success criterion from the R6 appendix."
        )
    source_rows = [["Study or research call", "Public source", "Slides"]]
    for key, (_, url) in refs.items():
        if url:
            pages = [slide_link(i) for i, s in enumerate(deck, 1) if key in s["refs"]]
            source_rows.append([key, source(refs, key), ", ".join(pages)])
    parts.extend(["## Source index", table(source_rows)])

    for i, s in enumerate(deck, 1):
        key = s["key"]
        parts.extend([
            f'<a id="slide-{i}"></a>',
            f"## {i:02d} · {key} · {s['title']}",
            f"**{s['origin']}**",
            s["setup"],
        ])
        if s["rows"]:
            parts.append(table(s["rows"]))
        parts.extend([f"**{s['result']}**", s["note"], s["cite"]])
        if s["refs"]:
            parts.append(" · ".join(source(refs, ref) for ref in s["refs"]))
        if key in index:
            parts.append(
                f"[Limitations and proposed tests](limitations.md#method-{index[key]})"
            )
    return parts


def limitations_guide(deck, refs, risks, index):
    counts = collections.Counter(item[0] for group in risks.values() for item in group)
    parts = [
        "# Where can a serving decision go wrong?",
        "An **Observed** entry reports a result under the conditions described. "
        "**Scope** identifies what the comparison can establish. A **Hypothesis** "
        "is a possible failure that needs a test. The last column proposes a way "
        "to check each claim. The same issue may affect several systems.",
        " · ".join(f"**{tag}** {counts[tag]}" for tag in ("Observed", "Scope", "Hypothesis")),
        "[Watch the lecture](https://selfserving.streamlit.app/) · "
        "[Evidence and sources](evidence.md) · [Transcript](transcript.md)",
        "## Find a method",
        " · ".join(f"[{key}](#method-{j})" for key, j in index.items()),
    ]
    for key, j in index.items():
        parts.extend([f'<a id="method-{j}"></a>', f"## {key}"])
        pages = [(i, s) for i, s in enumerate(deck, 1) if s["key"] == key]
        if key == "Relay R14":
            parts.append(
                "*Verifiable KV Capacity Planning and Admission for Agent Workflows*, "
                "Relay R14, unpublished experimental summary dated December 26, 2026. "
                "The first three entries cover GPU measurements. The final entry "
                "uses discrete-event simulation. R6 and R14 have different workloads "
                "and success criteria."
            )
        elif pages:
            links = ", ".join(slide_link(i, "evidence.md") for i, _ in pages)
            unique = dict.fromkeys(ref for _, s in pages for ref in s["refs"])
            parts.append(("Slide " if len(pages) == 1 else "Slides ") + links)
            if unique:
                parts.append(" · ".join(source(refs, ref) for ref in unique))
        parts.append(table([
            ["Evidence", "Issue", "Finding or possible failure", "Proposed test"],
            *risks[key],
        ]))
    return parts


def main():
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    deck, refs, risks = data["deck"], data["refs"], data["risks"]
    index = {key: i for i, key in enumerate(risks, 1)}
    guides = {
        "evidence.md": evidence_guide(deck, refs, index),
        "limitations.md": limitations_guide(deck, refs, risks, index),
    }
    for name, paragraphs in guides.items():
        (ROOT / name).write_text("\n\n".join(paragraphs) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
