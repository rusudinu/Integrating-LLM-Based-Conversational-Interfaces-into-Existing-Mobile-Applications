"""Write the aggregated survey results published in this repository.

The individual responses stay with the research team (the consent form promises that data are
used only in aggregate form and not shared beyond the team). This script turns that private file
into aggregates.csv: for each closed item and each respondent group, the number of answers on
each point of the 1-5 scale. Those counts are enough to recompute every per-item figure of
Tables 7 and 8 (means, SDs, medians, top-2 shares, Wilson intervals, Mann-Whitney U, Fisher tests).

Usage: python3 export_aggregates.py <responses.csv> aggregates.csv
"""
import csv
import sys

from analyze import ITEMS, USEFUL

GROUPS = {
    "gui_all": "Answered the graphical section (all)",
    "gui_single": "Answered only the graphical section",
    "chat_all": "Answered the chat section (all)",
    "chat_declared": "Answered the chat section and declared the chat mode",
}


def score(cell):
    return USEFUL[cell] if cell in USEFUL else int(cell)


def main(src, dst):
    rows = list(csv.reader(open(src, encoding="utf-8-sig")))
    header, rows = rows[0], rows[1:]
    gui = [r for r in rows if r[12].strip()]
    chat = [r for r in rows if r[32].strip()]
    members = {
        "gui_all": (gui, 12),
        "gui_single": ([r for r in gui if not r[32].strip()], 12),
        "chat_all": (chat, 32),
        "chat_declared": ([r for r in chat if r[2] == "Chat Mode"], 32),
    }
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "group_description", "item", "question", "n", "n_1", "n_2", "n_3", "n_4", "n_5"])
        for g, (rs, first) in members.items():
            for j, item in enumerate(ITEMS):
                col = first + j
                vals = [score(r[col]) for r in rs if r[col].strip()]
                question = " ".join(header[col].split())
                w.writerow([g, GROUPS[g], item, question, len(vals)] + [vals.count(v) for v in range(1, 6)])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
