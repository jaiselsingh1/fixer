#!/usr/bin/env python3
"""Build every Fixer theme from palette.json, after checking it. Run: python3 generate.py"""
import colorsys, json, os, sys, zipfile
import check, color

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "palette.json")))
VERSION = P["version"]
MODES = [("dark", "Fixer Dark"), ("light", "Fixer Light")]
HUES = list(P["hues"])
REPO = "https://github.com/jaiselsingh1/fixer"
SITE = "https://jaisel.env.pm/fixer"


def build_scales():
    """Every step of every hue, from the anchors in palette.json."""
    steps, n = P["steps"], P["neutral"]
    scales = {"neutral": {s: color.oklch(L, C, n["hue"]) for s, L, C in zip(steps, n["lightness"], n["chroma"])}}
    ends, share = P["ramp"]["lightness"], P["ramp"]["chroma"]
    for hue, anchor in P["hues"].items():
        (L4, C4, H4), (L6, C6, H6) = anchor["400"], anchor["600"]
        light = {**ends, "300": (ends["200"] + L4) / 2, "400": L4, "500": (L4 + L6) / 2, "600": L6,
                 "700": (L6 + ends["800"]) / 2}
        scales[hue] = {}
        for s in steps:
            t = min(1, max(0, (int(s) - 400) / 200))  # slide from the dark anchor to the light one
            C, H = C4 + (C6 - C4) * t, H4 + (H6 - H4) * t
            scales[hue][s] = color.oklch(light[s], C * share.get(s, 1), H)
    return scales


def resolve(mode):
    """Turn the role table into plain hex, which is all the app builders below see."""
    def look(ref):
        if ref in P["named"]:
            return P["named"][ref]
        family, step = ref.split(".")
        return SCALES[family][step]
    r = P["roles"][mode]
    c = {k: look(v) for k, v in r.items() if k not in ("accent", "ansiBright")}
    c.update({h: SCALES[h][r["accent"]] for h in HUES})
    order = ["oxblood", "moss", "brass", "slate", "plum", "verdigris"]
    c["ansi"] = [c["ansiBlack"], *(c[h] for h in order), c["ansiWhite"],
                 c["ansiBrightBlack"], *(SCALES[h][r["ansiBright"]] for h in order), c["ansiBrightWhite"]]
    return c


SCALES = build_scales()
THEME = {m: resolve(m) for m, _ in MODES}


def a(hex_, alpha):  # append alpha byte, alpha in 0..1
    return hex_ + format(round(alpha * 255), "02X")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


# ── Ghostty ──────────────────────────────────────────────────────────────
def ghostty(c):
    lines = [f"palette = {i}={h}" for i, h in enumerate(c["ansi"])]
    lines += [
        f"background = {c['bg1']}",
        f"foreground = {c['text']}",
        f"cursor-color = {c['brass']}",
        f"cursor-text = {c['bg1']}",
        f"selection-background = {c['selection']}",
        f"selection-foreground = {c['bright']}",
    ]
    return "\n".join(lines) + "\n"


# ── Zed ──────────────────────────────────────────────────────────────────
def zed_style(c, dark):
    s = {
        "background": c["bg0"], "surface.background": c["bg0"], "elevated_surface.background": c["bg2"],
        "panel.background": c["bg0"], "panel.focused_border": c["line2"],
        "border": c["line"], "border.variant": c["line"], "border.focused": c["line2"],
        "border.selected": c["line2"], "border.transparent": "#00000000", "border.disabled": c["line"],
        "element.background": c["bg2"], "element.hover": c["bg3"], "element.active": c["bg3"],
        "element.selected": c["bg3"], "element.disabled": c["bg2"],
        "ghost_element.background": "#00000000", "ghost_element.hover": c["bg2"],
        "ghost_element.active": c["bg3"], "ghost_element.selected": c["bg3"],
        "text": c["text"], "text.muted": c["muted"], "text.placeholder": c["muted"],
        "text.disabled": c["faint"], "text.accent": c["brass"],
        "icon": c["text2"], "icon.muted": c["muted"], "icon.disabled": c["faint"],
        "icon.placeholder": c["faint"], "icon.accent": c["brass"],
        "status_bar.background": c["bg0"], "title_bar.background": c["bg0"],
        "title_bar.inactive_background": c["bg0"], "toolbar.background": c["bg1"],
        "tab_bar.background": c["bg0"], "tab.inactive_background": c["bg0"], "tab.active_background": c["bg1"],
        "search.match_background": a(c["brass"], 0.25),
        "scrollbar.thumb.background": a(c["muted"], 0.25), "scrollbar.thumb.hover_background": a(c["muted"], 0.4),
        "scrollbar.thumb.border": "#00000000", "scrollbar.track.background": "#00000000",
        "scrollbar.track.border": "#00000000",
        "editor.foreground": c["text"], "editor.background": c["bg1"], "editor.gutter.background": c["bg1"],
        "editor.subheader.background": c["bg2"], "editor.active_line.background": a(c["bg3"], 0.6),
        "editor.highlighted_line.background": c["bg2"], "editor.line_number": c["faint"],
        "editor.active_line_number": c["text2"], "editor.hover_line_number": c["muted"],
        "editor.invisible": c["line2"], "editor.wrap_guide": c["line"], "editor.active_wrap_guide": c["line2"],
        "editor.indent_guide": c["line"], "editor.indent_guide_active": c["line2"],
        "editor.document_highlight.read_background": a(c["slate"], 0.15),
        "editor.document_highlight.write_background": a(c["brass"], 0.18),
        "terminal.background": c["bg1"], "terminal.foreground": c["text"],
        "terminal.bright_foreground": c["bright"], "terminal.dim_foreground": c["muted"],
        "link_text.hover": c["brass"],
        "conflict": c["brass"], "created": c["verdigris"], "deleted": c["oxblood"], "modified": c["slate"],
        "error": c["oxblood"], "warning": c["rust"], "success": c["verdigris"], "info": c["slate"],
        "hint": c["muted"], "predictive": c["faint"], "unreachable": c["faint"],
        "ignored": c["faint"], "hidden": c["faint"],
        "players": [{"cursor": c["brass"], "background": c["brass"], "selection": a(c["brass"], 0.22)}],
        "syntax": {},
    }
    names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    for i, n in enumerate(names):
        s[f"terminal.ansi.{n}"] = c["ansi"][i]
        s[f"terminal.ansi.bright_{n}"] = c["ansi"][i + 8]
        s[f"terminal.ansi.dim_{n}"] = c["ansi"][i]
    syn = {
        "comment": (c["comment"], "italic"), "comment.doc": (c["comment"], "italic"),
        "keyword": (c["slate"], None), "function": (c["brass"], None), "constructor": (c["verdigris"], None),
        "type": (c["verdigris"], None), "enum": (c["verdigris"], None), "tag": (c["verdigris"], None),
        "string": (c["moss"], None), "string.escape": (c["plum"], None), "string.regex": (c["plum"], None),
        "string.special": (c["plum"], None),
        "number": (c["rust"], None), "constant": (c["rust"], None), "boolean": (c["rust"], None),
        "property": (c["iris"], None), "attribute": (c["iris"], None), "variable": (c["text"], None),
        "variable.special": (c["plum"], None), "label": (c["plum"], None),
        "punctuation": (c["muted"], None), "punctuation.bracket": (c["muted"], None),
        "punctuation.delimiter": (c["muted"], None), "operator": (c["muted"], None),
        "title": (c["brass"], None), "emphasis": (c["text"], "italic"), "emphasis.strong": (c["bright"], None),
        "link_text": (c["slate"], None), "link_uri": (c["slate"], None),
        "text.literal": (c["moss"], None), "primary": (c["text"], None), "preproc": (c["plum"], None),
    }
    for k, (col, style) in syn.items():
        s["syntax"][k] = {"color": col, **({"font_style": style} if style else {})}
        if k in ("title", "emphasis.strong"):
            s["syntax"][k]["font_weight"] = 600
    return s


def zed():
    return {
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": "Fixer", "author": "Jaisel",
        "themes": [{"name": n, "appearance": m, "style": zed_style(THEME[m], m == "dark")} for m, n in MODES],
    }


# ── VS Code ──────────────────────────────────────────────────────────────
# Fills behind code stay thin so the code on them keeps its contrast; borders do the pointing.
FILL, LINE, WORD = 0.10, 0.06, 0.07


def vscode_theme(c, mode, name):
    colors = {
        "focusBorder": c["line2"], "foreground": c["text2"], "descriptionForeground": c["muted"],
        "errorForeground": c["oxblood"], "selection.background": c["selection"],
        "icon.foreground": c["text2"], "widget.shadow": "#00000000", "sash.hoverBorder": c["line2"],
        "textLink.foreground": c["slate"], "textLink.activeForeground": c["brass"],
        "textPreformat.foreground": c["verdigris"], "textBlockQuote.border": c["line2"],
        "button.background": c["text"], "button.foreground": c["bg0"], "button.hoverBackground": c["bright"],
        "button.secondaryBackground": c["bg3"], "button.secondaryForeground": c["text"],
        "badge.background": c["brass"], "badge.foreground": c["bg0"],
        "activityBar.background": c["bg0"], "activityBar.foreground": c["text"],
        "activityBar.inactiveForeground": c["faint"], "activityBar.border": c["line"],
        "activityBar.activeBorder": c["brass"], "activityBarBadge.background": c["brass"],
        "activityBarBadge.foreground": c["bg0"],
        "sideBar.background": c["bg0"], "sideBar.foreground": c["text2"], "sideBar.border": c["line"],
        "sideBarTitle.foreground": c["muted"], "sideBarSectionHeader.background": c["bg0"],
        "sideBarSectionHeader.foreground": c["muted"], "sideBarSectionHeader.border": c["line"],
        "list.activeSelectionBackground": c["bg3"], "list.activeSelectionForeground": c["bright"],
        "list.inactiveSelectionBackground": c["bg2"], "list.hoverBackground": c["bg2"],
        "list.focusOutline": c["line2"], "list.highlightForeground": c["brass"],
        "list.errorForeground": c["oxblood"], "list.warningForeground": c["rust"],
        "titleBar.activeBackground": c["bg0"], "titleBar.activeForeground": c["text2"],
        "titleBar.inactiveBackground": c["bg0"], "titleBar.inactiveForeground": c["faint"],
        "titleBar.border": c["line"],
        "editorGroupHeader.tabsBackground": c["bg0"], "editorGroupHeader.tabsBorder": c["line"],
        "editorGroup.border": c["line"],
        "tab.activeBackground": c["bg1"], "tab.activeForeground": c["bright"], "tab.inactiveBackground": c["bg0"],
        "tab.inactiveForeground": c["muted"], "tab.border": c["line"], "tab.activeBorderTop": c["brass"],
        "tab.hoverBackground": c["bg2"],
        "breadcrumb.foreground": c["muted"], "breadcrumb.focusForeground": c["text"],
        "editor.background": c["bg1"], "editor.foreground": c["text"],
        "editorLineNumber.foreground": c["faint"], "editorLineNumber.activeForeground": c["text2"],
        "editorCursor.foreground": c["brass"], "editor.selectionBackground": c["selection"],
        "editor.inactiveSelectionBackground": a(c["selection"], 0.6),
        "editor.lineHighlightBackground": a(c["bg3"], 0.5), "editor.lineHighlightBorder": "#00000000",
        "editor.findMatchBackground": a(c["brass"], FILL), "editor.findMatchBorder": c["brass"],
        "editor.findMatchHighlightBackground": a(c["brass"], FILL),
        "editor.wordHighlightBackground": a(c["slate"], FILL), "editor.wordHighlightStrongBackground": a(c["slate"], FILL),
        "editorIndentGuide.background1": c["line"], "editorIndentGuide.activeBackground1": c["line2"],
        "editorWhitespace.foreground": c["line2"], "editorRuler.foreground": c["line"],
        "editorBracketMatch.background": a(c["brass"], FILL), "editorBracketMatch.border": a(c["brass"], 0.5),
        "editorBracketHighlight.foreground1": c["muted"], "editorBracketHighlight.foreground2": c["slate"],
        "editorBracketHighlight.foreground3": c["plum"], "editorBracketHighlight.foreground4": c["verdigris"],
        "editorBracketHighlight.foreground5": c["iris"], "editorBracketHighlight.foreground6": c["brass"],
        "editorBracketHighlight.unexpectedBracket.foreground": c["oxblood"],
        "editorError.foreground": c["oxblood"], "editorWarning.foreground": c["rust"],
        "editorInfo.foreground": c["slate"], "editorHint.foreground": c["muted"],
        "editorGutter.addedBackground": c["verdigris"], "editorGutter.modifiedBackground": c["slate"],
        "editorGutter.deletedBackground": c["oxblood"],
        "editorWidget.background": c["bg2"], "editorWidget.border": c["line"],
        "editorHoverWidget.background": c["bg2"], "editorHoverWidget.border": c["line"],
        "editorSuggestWidget.background": c["bg2"], "editorSuggestWidget.border": c["line"],
        "editorSuggestWidget.selectedBackground": c["bg3"], "editorSuggestWidget.highlightForeground": c["brass"],
        "peekView.border": c["line2"], "peekViewEditor.background": c["bg2"],
        "peekViewResult.background": c["bg2"], "peekViewTitle.background": c["bg2"],
        "input.background": c["bg2"], "input.border": c["line"], "input.foreground": c["text"],
        "input.placeholderForeground": c["muted"], "inputOption.activeBorder": c["brass"],
        "dropdown.background": c["bg2"], "dropdown.border": c["line"],
        "quickInput.background": c["bg2"], "quickInputList.focusBackground": c["bg3"],
        "panel.background": c["bg0"], "panel.border": c["line"],
        "panelTitle.activeForeground": c["text"], "panelTitle.inactiveForeground": c["muted"],
        "panelTitle.activeBorder": c["brass"],
        "statusBar.background": c["bg0"], "statusBar.foreground": c["muted"], "statusBar.border": c["line"],
        "statusBar.noFolderBackground": c["bg0"], "statusBar.debuggingBackground": c["bg3"],
        "statusBarItem.remoteBackground": c["bg0"], "statusBarItem.remoteForeground": c["brass"],
        "scrollbar.shadow": "#00000000", "scrollbarSlider.background": a(c["muted"], 0.2),
        "scrollbarSlider.hoverBackground": a(c["muted"], 0.35), "scrollbarSlider.activeBackground": a(c["muted"], 0.5),
        "terminal.background": c["bg1"], "terminal.foreground": c["text"],
        "terminalCursor.foreground": c["brass"], "terminal.selectionBackground": c["selection"],
        "gitDecoration.modifiedResourceForeground": c["slate"], "gitDecoration.addedResourceForeground": c["verdigris"],
        "gitDecoration.untrackedResourceForeground": c["verdigris"], "gitDecoration.deletedResourceForeground": c["oxblood"],
        "gitDecoration.ignoredResourceForeground": c["faint"], "gitDecoration.conflictingResourceForeground": c["rust"],
        "notifications.background": c["bg2"], "notifications.border": c["line"],
        "menu.background": c["bg2"], "menu.selectionBackground": c["bg3"], "menu.border": c["line"],
        "statusBar.noFolderForeground": c["muted"], "statusBar.debuggingForeground": c["text"],
        "statusBarItem.hoverBackground": c["bg3"], "statusBarItem.hoverForeground": c["text"],
        "statusBarItem.activeBackground": c["line"], "statusBarItem.remoteHoverBackground": c["bg3"],
        "statusBarItem.remoteHoverForeground": c["brass"],
        "statusBarItem.prominentBackground": c["bg3"], "statusBarItem.prominentForeground": c["text"],
        "statusBarItem.prominentHoverBackground": c["line"], "statusBarItem.prominentHoverForeground": c["bright"],
        "statusBarItem.errorBackground": c["oxblood"], "statusBarItem.errorForeground": c["bg1"],
        "statusBarItem.warningBackground": c["rust"], "statusBarItem.warningForeground": c["bg1"],
        "banner.background": c["bg3"], "banner.foreground": c["text"], "banner.iconForeground": c["brass"],
        "minimap.background": c["bg1"], "disabledForeground": c["faint"],
        "editorGhostText.foreground": c["faint"], "editorCodeLens.foreground": c["muted"],
        "editorInlayHint.background": c["bg2"], "editorInlayHint.foreground": c["muted"],
        "editorStickyScroll.background": c["bg2"], "editorStickyScrollHover.background": c["bg3"],
        "editorStickyScroll.border": c["line"], "editorLink.activeForeground": c["slate"],
        "diffEditor.insertedLineBackground": a(c["verdigris"], LINE), "diffEditor.insertedTextBackground": a(c["verdigris"], WORD),
        "diffEditor.removedLineBackground": a(c["oxblood"], LINE), "diffEditor.removedTextBackground": a(c["oxblood"], WORD),
        "diffEditor.diagonalFill": c["line"], "diffEditor.unchangedRegionBackground": c["bg2"],
        "diffEditorGutter.insertedLineBackground": a(c["verdigris"], 0.2),
        "diffEditorGutter.removedLineBackground": a(c["oxblood"], 0.2),
        "merge.currentHeaderBackground": a(c["verdigris"], 0.3), "merge.currentContentBackground": a(c["verdigris"], LINE),
        "merge.incomingHeaderBackground": a(c["iris"], 0.3), "merge.incomingContentBackground": a(c["iris"], LINE),
        "editorOverviewRuler.border": "#00000000", "editorOverviewRuler.errorForeground": c["oxblood"],
        "editorOverviewRuler.warningForeground": c["rust"], "editorOverviewRuler.infoForeground": c["slate"],
        "editorOverviewRuler.findMatchForeground": a(c["brass"], 0.6),
        "peekViewEditor.matchHighlightBackground": a(c["brass"], FILL),
        "peekViewResult.matchHighlightBackground": a(c["brass"], FILL),
        "peekViewResult.selectionBackground": c["bg3"], "peekViewTitleLabel.foreground": c["text"],
        "peekViewTitleDescription.foreground": c["muted"],
        "gitDecoration.stageModifiedResourceForeground": c["slate"],
        "gitDecoration.stageDeletedResourceForeground": c["oxblood"],
        "gitDecoration.renamedResourceForeground": c["plum"],
        "gitDecoration.submoduleResourceForeground": c["iris"],
        "charts.foreground": c["text"], "charts.lines": c["line2"], "charts.red": c["oxblood"],
        "charts.orange": c["rust"], "charts.yellow": c["brass"], "charts.green": c["moss"],
        "charts.blue": c["slate"], "charts.purple": c["iris"],
        "testing.iconPassed": c["verdigris"], "testing.iconFailed": c["oxblood"], "testing.iconErrored": c["oxblood"],
        "testing.iconQueued": c["rust"], "testing.iconSkipped": c["muted"], "testing.iconUnset": c["muted"],
        "debugIcon.breakpointForeground": c["oxblood"], "editor.stackFrameHighlightBackground": a(c["brass"], FILL),
        "inputValidation.errorBackground": c["bg2"], "inputValidation.errorBorder": c["oxblood"],
        "inputValidation.warningBackground": c["bg2"], "inputValidation.warningBorder": c["rust"],
        "inputValidation.infoBackground": c["bg2"], "inputValidation.infoBorder": c["slate"],
        "menu.foreground": c["text"], "menu.selectionForeground": c["bright"], "menu.separatorBackground": c["line"],
        "notifications.foreground": c["text"], "notificationsErrorIcon.foreground": c["oxblood"],
        "notificationsWarningIcon.foreground": c["rust"], "notificationsInfoIcon.foreground": c["slate"],
        "progressBar.background": c["brass"], "keybindingLabel.background": c["bg3"],
        "keybindingLabel.foreground": c["text2"], "keybindingLabel.border": c["line2"],
        "keybindingLabel.bottomBorder": c["line2"], "settings.headerForeground": c["bright"],
        "settings.modifiedItemIndicator": c["brass"], "tree.indentGuidesStroke": c["line2"],
    }
    names = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]
    for i, n in enumerate(names):
        colors[f"terminal.ansi{n}"] = c["ansi"][i]
        colors[f"terminal.ansiBright{n}"] = c["ansi"][i + 8]

    def tok(scope, fg, style=None):
        t = {"scope": scope, "settings": {"foreground": fg}}
        if style is not None:
            t["settings"]["fontStyle"] = style
        return t

    tokens = [
        tok(["comment", "punctuation.definition.comment"], c["comment"], "italic"),
        tok(["variable", "variable.other", "meta.definition.variable", "meta.template.expression",
             "variable.parameter"], c["text"]),
        tok(["punctuation", "meta.brace", "keyword.operator"], c["muted"]),
        tok(["keyword", "storage", "storage.type", "storage.modifier", "keyword.control", "keyword.operator.new",
             "keyword.operator.expression", "keyword.operator.logical.python", "punctuation.definition.list.begin"],
            c["slate"]),
        tok(["entity.name.function", "support.function", "meta.function-call.generic",
             "entity.other.attribute-name.class.css", "entity.other.attribute-name.id.css"], c["brass"]),
        tok(["entity.name.type", "entity.name.class", "support.type", "support.class", "entity.other.inherited-class",
             "entity.name.tag", "entity.name.namespace", "storage.type.primitive", "storage.type.built-in",
             "storage.type.java", "support.type.python"], c["verdigris"]),
        tok(["string", "punctuation.definition.string", "storage.type.string", "markup.inline.raw"], c["moss"]),
        tok(["constant.character.escape", "constant.character.format", "string.regexp",
             "constant.other.character-class", "keyword.control.anchor.regexp", "keyword.operator.quantifier.regexp",
             "keyword.operator.or.regexp", "keyword.other.regexp", "punctuation.definition.group.regexp",
             "punctuation.definition.template-expression", "punctuation.section.embedded"], c["plum"]),
        tok(["constant.numeric", "constant.language", "constant.other", "support.constant", "keyword.other.unit",
             "variable.other.enummember"], c["rust"]),
        tok(["entity.other.attribute-name", "support.type.property-name", "meta.object-literal.key",
             "variable.other.property", "variable.other.object.property", "variable.object.property",
             "support.variable.property", "meta.attribute.python"], c["iris"]),
        tok(["variable.language", "variable.parameter.function.language.special", "entity.name.function.decorator",
             "punctuation.definition.decorator", "punctuation.decorator", "entity.name.function.preprocessor",
             "keyword.control.directive"], c["plum"]),
        tok(["markup.heading", "entity.name.section", "punctuation.definition.heading"], c["brass"], "bold"),
        tok(["markup.italic"], c["text"], "italic"),
        tok(["markup.bold"], c["bright"], "bold"),
        tok(["markup.underline.link", "string.other.link"], c["slate"]),
        tok(["markup.quote"], c["muted"], "italic"),
        tok(["markup.inserted"], c["verdigris"]), tok(["markup.deleted"], c["oxblood"]),
        tok(["markup.changed"], c["slate"]),
        tok(["invalid"], c["oxblood"]),
    ]
    # What a language server knows beats what a grammar guesses, so both must agree.
    semantic = {
        "namespace": c["verdigris"], "type": c["verdigris"], "class": c["verdigris"], "interface": c["verdigris"],
        "struct": c["verdigris"], "enum": c["verdigris"], "typeParameter": c["verdigris"],
        "function": c["brass"], "method": c["brass"], "macro": c["plum"], "decorator": c["plum"],
        "variable": c["text"], "parameter": c["text"], "selfParameter": c["plum"], "clsParameter": c["plum"],
        "variable.classMember": c["iris"], "builtinConstant": c["rust"], "string.escapeCharacter": c["plum"],
        "*.decorator": c["plum"], "*.invalid": c["oxblood"],  # these names are Pylance's
        "property": c["iris"], "enumMember": c["rust"], "number": c["rust"], "string": c["moss"],
        "regexp": c["plum"], "keyword": c["slate"], "operator": c["muted"],
        "comment": {"foreground": c["comment"], "italic": True},
    }
    return {"name": name, "type": mode, "semanticHighlighting": True, "semanticTokenColors": semantic,
            "colors": colors, "tokenColors": tokens}


def vscode_package():
    """The extension folder's generated files, and an installable .vsix in build/ (not committed)."""
    pkg = {
        "name": "fixer-theme", "displayName": "Fixer", "publisher": "jaisel", "version": VERSION,
        "description": P["about"], "license": "MIT", "engines": {"vscode": "^1.70.0"}, "categories": ["Themes"],
        "keywords": ["theme", "color-theme", "dark", "light"], "homepage": SITE, "repository": {"type": "git", "url": REPO + ".git"},
        "contributes": {"themes": [
            {"label": n, "uiTheme": "vs-dark" if m == "dark" else "vs", "path": f"./themes/fixer-{m}.json"}
            for m, n in MODES]},
    }
    ext = os.path.join(HERE, "vscode")
    write(os.path.join(ext, "package.json"), json.dumps(pkg, indent=2) + "\n")
    for m, n in MODES:
        write(os.path.join(ext, "themes", f"fixer-{m}.json"), json.dumps(vscode_theme(THEME[m], m, n), indent=2) + "\n")
    about = P["about"].replace("&", "&amp;").replace("<", "&lt;")
    manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="fixer-theme" Version="{VERSION}" Publisher="jaisel"/>
    <DisplayName>Fixer</DisplayName>
    <Description xml:space="preserve">{about}</Description>
    <Categories>Themes</Categories>
    <License>extension/LICENSE</License>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.70.0"/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui,workspace"/>
    </Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>
"""
    ctypes = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension=".json" ContentType="application/json"/><Default Extension=".md" ContentType="text/markdown"/>'
              '<Default Extension=".vsixmanifest" ContentType="text/xml"/>'
              '<Override PartName="/extension/LICENSE" ContentType="text/plain"/></Types>')
    vsix = os.path.join(HERE, "build", f"fixer-theme-{VERSION}.vsix")
    os.makedirs(os.path.dirname(vsix), exist_ok=True)
    with zipfile.ZipFile(vsix, "w", zipfile.ZIP_DEFLATED) as z:
        def add(name, text):  # fixed date, so the same palette gives the same file
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
        add("[Content_Types].xml", ctypes)
        add("extension.vsixmanifest", manifest)
        add("extension/LICENSE", open(os.path.join(HERE, "LICENSE")).read())
        for f in ("package.json", "README.md", "themes/fixer-dark.json", "themes/fixer-light.json"):
            add("extension/" + f, open(os.path.join(ext, f)).read())
    return vsix


# ── Obsidian ─────────────────────────────────────────────────────────────
def rgb(hex_):
    return ", ".join(str(int(hex_[i:i + 2], 16)) for i in (1, 3, 5))


def hsl(hex_):
    h, l, s = colorsys.rgb_to_hls(*(int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return round(h * 360), round(s * 100), round(l * 100)


def obsidian_mode(mode):
    c, n = THEME[mode], SCALES["neutral"]
    ui3, tx4 = (n["700"], n["700"]) if mode == "dark" else (n["300"], n["400"])
    h, s, l = hsl(c["brass"])
    groups = [
        ("Minimal theme", {
            "bg1": c["bg1"], "bg2": c["bg0"], "bg3": f"rgba({rgb(c['text'])}, 0.05)",
            "ui1": c["line"], "ui2": c["line2"], "ui3": ui3,
            "tx1": c["text"], "tx2": c["muted"], "tx3": c["faint"], "tx4": tx4,
            "hl1": f"rgba({rgb(c['brass'])}, 0.20)", "hl2": f"rgba({rgb(c['brass'])}, 0.28)"}),
        ("Default theme", {
            "background-primary": c["bg1"], "background-primary-alt": c["bg2"],
            "background-secondary": c["bg0"], "background-secondary-alt": c["bg2"],
            "background-modifier-border": c["line"], "background-modifier-border-hover": c["line2"],
            "background-modifier-hover": f"rgba({rgb(c['text'])}, 0.05)",
            "text-normal": c["text"], "text-muted": c["muted"], "text-faint": c["faint"],
            "text-selection": f"rgba({rgb(c['brass'])}, 0.20)", "text-highlight-bg": f"rgba({rgb(c['brass'])}, 0.28)"}),
        ("Accent", {"accent-h": h, "accent-s": f"{s}%", "accent-l": f"{l}%"}),
        ("Code", {
            "code-background": c["bg2"], "code-normal": c["text"], "code-comment": c["comment"],
            "code-function": c["brass"], "code-keyword": c["slate"], "code-string": c["moss"],
            "code-value": c["rust"], "code-property": c["iris"], "code-tag": c["verdigris"],
            "code-important": c["plum"], "code-operator": c["muted"], "code-punctuation": c["muted"]}),
        ("Hues", {}),
    ]
    for name, hue in (("red", "oxblood"), ("orange", "rust"), ("yellow", "brass"), ("green", "moss"),
                      ("cyan", "verdigris"), ("blue", "slate"), ("purple", "iris"), ("pink", "plum")):
        groups[-1][1][f"color-{name}"] = c[hue]
        groups[-1][1][f"color-{name}-rgb"] = rgb(c[hue])
    body = "\n".join(f"  /* {g} */\n" + "\n".join(f"  --{k}: {v};" for k, v in vs.items()) for g, vs in groups)
    return f"body.theme-{mode},\n.theme-{mode}.minimal-flexoki-{mode} {{\n{body}\n}}\n"


def obsidian():
    return (f"/* Fixer {VERSION}: colours for Obsidian, with or without the Minimal theme.\n"
            f"   Generated from palette.json. {REPO} */\n\n" + obsidian_mode("dark") + "\n" + obsidian_mode("light"))


# ── CSS and JSON ─────────────────────────────────────────────────────────
def public(mode):
    """The resolved theme under the names other people see."""
    c = THEME[mode]
    return {**{name: c[k] for k, (name, _) in ROLES.items()}, **{h: c[h] for h in HUES}}


def css():
    def block(selector, values, pad=""):
        return f"{pad}{selector} {{\n" + "\n".join(f"{pad}  --fixer-{k}: {v};" for k, v in values.items()) + f"\n{pad}}}\n"
    scale = {f"{h}-{s}": v for h, steps in SCALES.items() for s, v in steps.items()}
    return (f"/* Fixer {VERSION}. Generated from palette.json. {REPO} */\n\n" + block(":root", {**P["named"], **scale})
            + "\n/* Roles follow the system. Set data-theme to \"light\" or \"dark\" to choose. */\n"
            + block(":root", public("light"))
            + "\n@media (prefers-color-scheme: dark) {\n" + block(':root:not([data-theme="light"])', public("dark"), "  ") + "}\n\n"
            + block(':root[data-theme="dark"]', public("dark")))


def as_json():
    return json.dumps({"name": P["name"], "version": VERSION, "named": P["named"], "scales": SCALES,
                       "jobs": JOBS, "uses": {name: use for name, use in ROLES.values()},
                       "themes": {m: public(m) for m, _ in MODES}}, indent=2) + "\n"


# ── Images ───────────────────────────────────────────────────────────────
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SNIPPET = [  # (role, text) runs, one list per line
    [("comment", "# Pull grows with distance, so it is always against x.")],
    [("plum", "@dataclass")],
    [("slate", "class"), ("text", " "), ("verdigris", "Spring"), ("muted", ":")],
    [("iris", "    stiffness"), ("muted", ": "), ("verdigris", "float"), ("muted", " = "), ("rust", "120.0")],
    [("iris", "    label"), ("muted", ": "), ("verdigris", "str"), ("muted", " = "), ("moss", '"coil"')],
    [],
    [("slate", "    def"), ("text", " "), ("brass", "force"), ("muted", "("), ("plum", "self"), ("muted", ", "),
     ("text", "x"), ("muted", "):")],
    [("slate", "        if"), ("text", " x "), ("slate", "is"), ("text", " "), ("rust", "None"), ("muted", ":")],
    [("slate", "            raise"), ("text", " "), ("verdigris", "ValueError"), ("muted", "("), ("moss", '"no x"'), ("muted", ")")],
    [("slate", "        return"), ("muted", " -"), ("plum", "self"), ("muted", "."), ("iris", "stiffness"),
     ("muted", " * "), ("text", "x")],
]


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f"<title>{title}</title>\n" + "\n".join(body) + "\n</svg>\n")


def image_code(mode, name):
    c, w, h = THEME[mode], 720, 380
    out = [f'<rect width="{w}" height="{h}" rx="10" fill="{c["bg1"]}"/>',
           f'<g font-family="{MONO}" font-size="16" xml:space="preserve">']
    for i, line in enumerate(SNIPPET):
        y = 48 + i * 27
        out.append(f'<text x="28" y="{y}" fill="{c["faint"]}" font-size="13">{i + 1:>2}</text>')
        runs = "".join(f'<tspan fill="{c[role]}">{t.replace("&", "&amp;").replace("<", "&lt;").replace(" ", chr(160))}</tspan>'
                       for role, t in line)
        out.append(f'<text x="66" y="{y}">{runs}</text>')
    out.append("</g>")
    size = (w - 56 - 7 * 8) / 8
    out += [f'<rect x="{28 + i * (size + 8):.1f}" y="328" width="{size:.1f}" height="24" rx="4" fill="{c[hue]}"/>'
            for i, hue in enumerate(HUES)]
    return svg(w, h, f"Python code in {name}", out)


def image_palette():
    c, cell, left, top = THEME["light"], 60, 120, 52
    steps, rows = P["steps"], list(SCALES)
    w, h = left + cell * len(steps) + 28, top + 44 * len(rows) + 24
    out = [f'<rect width="{w}" height="{h}" rx="10" fill="{c["bg1"]}"/>', f'<g font-family="{MONO}" font-size="12">']
    out += [f'<text x="{left + i * cell + cell / 2:.0f}" y="34" text-anchor="middle" fill="{c["muted"]}">{s}</text>'
            for i, s in enumerate(steps)]
    for r, hue in enumerate(rows):
        y = top + r * 44
        out.append(f'<text x="28" y="{y + 25}" fill="{c["text"]}">{hue}</text>')
        out += [f'<rect x="{left + i * cell}" y="{y}" width="{cell}" height="40" fill="{SCALES[hue][s]}"/>'
                for i, s in enumerate(steps)]
    out.append("</g>")
    return svg(w, h, "Every step of every Fixer hue", out)


JOBS = {
    "oxblood": "Errors, deletions", "rust": "Numbers, constants, warnings", "brass": "Functions, cursor, focus",
    "moss": "Strings", "verdigris": "Types, additions", "slate": "Keywords, links, info, modified",
    "iris": "Properties, attributes", "plum": "`self` and `this`, decorators, escapes",
}
ROLES = {  # short name used by the builders: (public name, use)
    "bg1": ("background", "Editor, terminal and page background"), "bg0": ("panel", "Side panels, title bar, status bar"),
    "bg2": ("surface", "Popups, inputs, hover"), "bg3": ("surface-selected", "Selected list item"),
    "line": ("border", "Borders"), "line2": ("border-strong", "Strong borders"),
    "faint": ("faint", "Line numbers, disabled text"), "muted": ("muted", "Labels, punctuation"),
    "comment": ("comment", "Comments"), "text2": ("text-secondary", "Secondary text"), "text": ("text", "Body text"),
    "bright": ("text-strong", "Emphasis"), "selection": ("selection", "Selected text background"),
}


def table(head, rows):
    return "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows])


def document(tightest):
    """Refill the generated tables in docs/PALETTE.md, so they cannot drift from the palette."""
    d, l = THEME["dark"], THEME["light"]
    ratio = lambda c, h: f"{color.contrast(c[h], c['bg1']):.1f}:1"
    tables = {
        "hues": table(["Hue", "Job", "Dark", "Contrast", "Light", "Contrast"],
                      [[h.title(), JOBS[h], f"`{d[h]}`", ratio(d, h), f"`{l[h]}`", ratio(l, h)] for h in HUES]),
        "checks": table(["Mode", "Rule", "Closest call", "Measured", "Floor"], tightest),
        "scales": table(["Step", *(h.title() for h in SCALES)],
                        [[s, *(f"`{SCALES[h][s]}`" for h in SCALES)] for s in P["steps"]]),
        "named": table(["Name", "Value"], [[k.title(), f"`{v}`"] for k, v in P["named"].items()]),
        "roles": table(["Role", "Use", "Dark", "Light"],
                       [[f"`{name}`", use, f"`{d[k]}`", f"`{l[k]}`"] for k, (name, use) in ROLES.items()]),
    }
    for path in ("docs/PALETTE.md", "README.md"):
        path = os.path.join(HERE, path)
        text = open(path).read()
        for name, body in tables.items():
            start = f"<!-- table:{name} -->"
            if start in text:
                before, rest = text.split(start)
                text = before + start + "\n\n" + body + "\n\n" + rest[rest.index("<!-- end -->"):]
        write(path, text)


def build():
    failed, tightest = False, []
    for m, n in MODES:
        rows, bad = check.check(vscode_theme(THEME[m], m, n), {h: THEME[m][h] for h in HUES})
        check.report(n, rows, bad)
        failed |= bool(bad)
        for rule in dict.fromkeys(r[0] for r in rows):
            low = min((r for r in rows if r[0] == rule), key=lambda r: r[2])
            tightest.append([m.title(), rule, low[1], f"{low[2]:.{2 if low[3] >= 3 else 3}f}", str(low[3])])
    if failed:
        sys.exit("Nothing written: the palette breaks its own rules.")
    for m, n in MODES:
        write(os.path.join(HERE, "ghostty", n), ghostty(THEME[m]))
        write(os.path.join(HERE, "images", f"fixer-{m}.svg"), image_code(m, n))
    write(os.path.join(HERE, "images", "palette.svg"), image_palette())
    write(os.path.join(HERE, "zed", "fixer.json"), json.dumps(zed(), indent=2) + "\n")
    write(os.path.join(HERE, "obsidian", "fixer.css"), obsidian())
    write(os.path.join(HERE, "css", "fixer.css"), css())
    write(os.path.join(HERE, "css", "fixer.json"), as_json())
    document(tightest)
    print("built:", os.path.relpath(vscode_package(), HERE))


if __name__ == "__main__":
    build()
