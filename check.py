#!/usr/bin/env python3
"""Hold the built VS Code themes to Fixer's rules. Run: python3 check.py"""
import itertools, json, os, re, sys
from color import contrast, distance, flatten

HERE = os.path.dirname(os.path.abspath(__file__))
TEXT, BODY, FAINT, APART, APART_CVD, SEEN = 4.5, 7.0, 3.0, 0.07, 0.05, 0.045

# Text a person has to read, and what it sits on. Tuples on the right are layers, bottom first.
READ = [
    ("sideBar.foreground", "sideBar.background"), ("sideBarTitle.foreground", "sideBar.background"),
    ("sideBarSectionHeader.foreground", "sideBarSectionHeader.background"),
    ("list.activeSelectionForeground", "list.activeSelectionBackground"),
    ("sideBar.foreground", "list.inactiveSelectionBackground"), ("sideBar.foreground", "list.hoverBackground"),
    ("list.highlightForeground", "quickInput.background"), ("list.highlightForeground", "quickInputList.focusBackground"),
    ("statusBar.foreground", "statusBar.background"), ("statusBarItem.remoteForeground", "statusBarItem.remoteBackground"),
    ("statusBarItem.prominentForeground", "statusBarItem.prominentBackground"),
    ("statusBarItem.hoverForeground", "statusBarItem.hoverBackground"),
    ("statusBarItem.errorForeground", "statusBarItem.errorBackground"),
    ("statusBarItem.warningForeground", "statusBarItem.warningBackground"),
    ("statusBar.debuggingForeground", "statusBar.debuggingBackground"), ("banner.foreground", "banner.background"),
    ("titleBar.activeForeground", "titleBar.activeBackground"),
    ("tab.activeForeground", "tab.activeBackground"), ("tab.inactiveForeground", "tab.inactiveBackground"),
    ("breadcrumb.foreground", "editor.background"),
    ("input.foreground", "input.background"), ("input.placeholderForeground", "input.background"),
    ("button.foreground", "button.background"), ("button.secondaryForeground", "button.secondaryBackground"),
    ("badge.foreground", "badge.background"), ("activityBarBadge.foreground", "activityBarBadge.background"),
    ("panelTitle.activeForeground", "panel.background"), ("panelTitle.inactiveForeground", "panel.background"),
    ("descriptionForeground", "editorWidget.background"), ("foreground", "editorWidget.background"),
    ("editorSuggestWidget.highlightForeground", "editorSuggestWidget.selectedBackground"),
    ("errorForeground", "editorWidget.background"), ("terminal.foreground", "terminal.background"),
    ("gitDecoration.modifiedResourceForeground", "sideBar.background"),
    ("gitDecoration.addedResourceForeground", "sideBar.background"),
    ("gitDecoration.untrackedResourceForeground", "sideBar.background"),
    ("gitDecoration.deletedResourceForeground", "sideBar.background"),
    ("gitDecoration.conflictingResourceForeground", "sideBar.background"),
]
QUIET = [
    ("editorLineNumber.foreground", "editor.background"), ("activityBar.inactiveForeground", "activityBar.background"),
    ("titleBar.inactiveForeground", "titleBar.inactiveBackground"), ("disabledForeground", "sideBar.background"),
    ("gitDecoration.ignoredResourceForeground", "sideBar.background"),
]
# Everything that can be painted behind code.
BEHIND = [
    ("editor.selectionBackground",), ("editor.inactiveSelectionBackground",), ("editor.lineHighlightBackground",),
    ("editor.findMatchBackground",), ("editor.findMatchHighlightBackground",),
    ("editor.wordHighlightBackground",), ("editor.wordHighlightStrongBackground",),
    ("editorBracketMatch.background",), ("editorStickyScroll.background",),
    ("diffEditor.insertedLineBackground", "diffEditor.insertedTextBackground"),
    ("diffEditor.removedLineBackground", "diffEditor.removedTextBackground"),
    ("merge.currentContentBackground",), ("merge.incomingContentBackground",),
]
ANSI = ["Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]


def check(theme, accents):
    """Return (rows, failures). A row is (rule, what, measured, floor)."""
    ui, rows, missing = theme["colors"], [], []
    page = ui["editor.background"]

    def get(key):
        if key not in ui:
            missing.append(key)
        return ui.get(key)

    code = {}
    for t in theme["tokenColors"]:
        scope = t["scope"][0] if isinstance(t["scope"], list) else t["scope"]
        if "foreground" in t["settings"]:
            code.setdefault(t["settings"]["foreground"], scope)
    for k, v in theme.get("semanticTokenColors", {}).items():
        v = v if isinstance(v, str) else v.get("foreground")
        if v:
            code.setdefault(v, k)

    rows.append(("1 body text", "editor.foreground", contrast(ui["editor.foreground"], page), BODY))
    for c, scope in code.items():
        rows.append(("1 code", scope, contrast(c, page), TEXT))
    for n in ANSI:
        for k in (f"terminal.ansi{n}", f"terminal.ansiBright{n}"):
            rows.append(("1 terminal", k, contrast(ui[k], ui["terminal.background"]), TEXT))
    for rule, pairs, floor in (("2 interface", READ, TEXT), ("2 quiet", QUIET, FAINT)):
        for fg, bg in pairs:
            f, b = get(fg), get(bg)
            if f and b:
                rows.append((rule, f"{fg} on {bg}", contrast(f, flatten(b, page)), floor))
    for layers in BEHIND:
        got = [get(l) for l in layers]
        if None in got:
            continue
        under = page
        for l in got:
            under = flatten(l, under)
        worst = min(code, key=lambda c: contrast(c, under))
        rows.append(("3 code on fill", f"{code[worst]} on {layers[-1]}", contrast(worst, under), TEXT))
    for (a, x), (b, y) in itertools.combinations(accents.items(), 2):
        rows.append(("4 apart", f"{a} / {b}", distance(x, y), APART))
    for what, a, b in (("added / deleted", "gitDecoration.addedResourceForeground", "gitDecoration.deletedResourceForeground"),
                       ("error / warning", "editorError.foreground", "editorWarning.foreground")):
        for kind in ("deutan", "protan"):
            rows.append(("5 colour blind", f"{what}, {kind}", distance(ui[a], ui[b], kind), APART_CVD))
    # Rule 3 alone would be happiest with no fill at all, so the selection must also be visible.
    rows.append(("6 selection seen", "editor.selectionBackground", distance(ui["editor.selectionBackground"], page), SEEN))
    bad = [r for r in rows if r[2] < r[3]]
    bad += [("missing", k, 0, 1) for k in dict.fromkeys(missing)]
    bad += [("not a colour", k, 0, 1) for k, v in ui.items() if not re.fullmatch(r"#[0-9A-F]{6}([0-9A-F]{2})?", v)]
    return rows, bad


def report(name, rows, bad):
    print(f"{name}: {len(rows)} checks, {len(bad)} failed")
    for rule in dict.fromkeys(r[0] for r in rows):
        low = min((r for r in rows if r[0] == rule), key=lambda r: r[2])
        print(f"  {rule:16} tightest {low[2]:6.3f}  floor {low[3]:<5} {low[1]}")
    for r in bad:
        print(f"  FAIL {r[0]}: {r[1]} {r[2]:.3f} < {r[3]}")


if __name__ == "__main__":
    from generate import HUES, MODES, THEME
    failed = False
    for mode, name in MODES:
        path = os.path.join(HERE, "dist", "vscode", "extension", "themes", f"fixer-{mode}.json")
        rows, bad = check(json.load(open(path)), {h: THEME[mode][h] for h in HUES})
        report(name, rows, bad)
        failed |= bool(bad)
    sys.exit(failed)
