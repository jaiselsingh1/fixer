#!/usr/bin/env python3
"""Build every Fixer theme from palette.json, after checking it. Run: python3 generate.py"""
import json, os, shutil, sys, zipfile
import check, color

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "palette.json")))
DIST = os.path.join(HERE, "dist")
VERSION = P["version"]
MODES = [("dark", "Fixer Dark"), ("light", "Fixer Light")]
HUES = list(P["hues"])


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


def vscode_package(root):
    pkg = {
        "name": "fixer-theme", "displayName": "Fixer", "publisher": "jaisel", "version": VERSION,
        "description": P["about"], "engines": {"vscode": "^1.70.0"}, "categories": ["Themes"],
        "contributes": {"themes": [
            {"label": n, "uiTheme": "vs-dark" if m == "dark" else "vs", "path": f"./themes/fixer-{m}.json"}
            for m, n in MODES]},
    }
    ext = os.path.join(root, "extension")
    write(os.path.join(ext, "package.json"), json.dumps(pkg, indent=2))
    for m, n in MODES:
        write(os.path.join(ext, "themes", f"fixer-{m}.json"), json.dumps(vscode_theme(THEME[m], m, n), indent=2))
    write(os.path.join(ext, "README.md"), f"# Fixer\n\n{P['about']}\n")
    manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="fixer-theme" Version="{VERSION}" Publisher="jaisel"/>
    <DisplayName>Fixer</DisplayName>
    <Description xml:space="preserve">{P['about']}</Description>
    <Categories>Themes</Categories>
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
              '<Default Extension=".vsixmanifest" ContentType="text/xml"/></Types>')
    vsix = os.path.join(DIST, f"fixer-theme-{VERSION}.vsix")
    with zipfile.ZipFile(vsix, "w", zipfile.ZIP_DEFLATED) as z:
        def add(name, text):  # fixed date, so the same palette gives the same file
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
        add("[Content_Types].xml", ctypes)
        add("extension.vsixmanifest", manifest)
        for dp, _, fs in os.walk(ext):
            for f in sorted(fs):
                full = os.path.join(dp, f)
                add(os.path.relpath(full, root), open(full).read())
    return vsix


JOBS = {
    "oxblood": "Errors, deletions", "rust": "Numbers, constants, warnings", "brass": "Functions, cursor, focus",
    "moss": "Strings", "verdigris": "Types, additions", "slate": "Keywords, links, info, modified",
    "iris": "Properties, attributes", "plum": "`self` and `this`, decorators, escapes",
}
USES = {
    "bg0": "Side panels, title bar, status bar", "bg1": "Editor and terminal background", "bg2": "Popups, inputs, hover",
    "bg3": "Selected list item", "line": "Borders", "line2": "Strong borders", "faint": "Line numbers, disabled text",
    "muted": "Labels, punctuation", "comment": "Comments", "text2": "Secondary text", "text": "Body text",
    "bright": "Emphasis", "selection": "Selected text background",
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
                       [[f"`{k}`", u, f"`{d[k]}`", f"`{l[k]}`"] for k, u in USES.items()]),
    }
    path = os.path.join(HERE, "docs", "PALETTE.md")
    text = open(path).read()
    for name, body in tables.items():
        start = f"<!-- table:{name} -->"
        before, rest = text.split(start)
        text = before + start + "\n\n" + body + "\n\n" + rest[rest.index("<!-- end -->"):]
    open(path, "w").write(text)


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
    shutil.rmtree(DIST, ignore_errors=True)
    for m, n in MODES:
        write(os.path.join(DIST, "ghostty", n), ghostty(THEME[m]))
    write(os.path.join(DIST, "zed", "fixer.json"), json.dumps(zed(), indent=2))
    document(tightest)
    print("vsix:", vscode_package(os.path.join(DIST, "vscode")))


if __name__ == "__main__":
    build()
