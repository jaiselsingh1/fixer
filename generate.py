#!/usr/bin/env python3
"""Generate every Fixer theme from palette.json. Run: python3 generate.py"""
import json, os, shutil, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "palette.json")))
DIST = os.path.join(HERE, "dist")
VERSION = "0.1.0"
MODES = [("dark", "Fixer Dark"), ("light", "Fixer Light")]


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
        "text": c["text"], "text.muted": c["muted"], "text.placeholder": c["faint"],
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
        "conflict": c["brass"], "created": c["sage"], "deleted": c["oxblood"], "modified": c["slate"],
        "error": c["oxblood"], "warning": c["brass"], "success": c["sage"], "info": c["slate"],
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
        "comment": (c["faint"], "italic"), "comment.doc": (c["muted"], "italic"),
        "keyword": (c["text2"], None), "function": (c["bright"], None), "constructor": (c["tan"], None),
        "type": (c["tan"], None), "enum": (c["tan"], None), "tag": (c["tan"], None),
        "string": (c["sage"], None), "string.escape": (c["slate"], None), "string.regex": (c["slate"], None),
        "string.special": (c["slate"], None),
        "number": (c["brass"], None), "constant": (c["brass"], None), "boolean": (c["brass"], None),
        "property": (c["text"], None), "attribute": (c["text2"], None), "variable": (c["text"], None),
        "variable.special": (c["plum"], None), "label": (c["plum"], None),
        "punctuation": (c["muted"], None), "punctuation.bracket": (c["muted"], None),
        "punctuation.delimiter": (c["muted"], None), "operator": (c["muted"], None),
        "title": (c["bright"], None), "emphasis": (c["text"], "italic"), "emphasis.strong": (c["bright"], None),
        "link_text": (c["slate"], None), "link_uri": (c["slate"], None),
        "text.literal": (c["sage"], None), "primary": (c["text"], None), "preproc": (c["plum"], None),
    }
    for k, (col, style) in syn.items():
        s["syntax"][k] = {"color": col, **({"font_style": style} if style else {})}
        if k in ("title", "emphasis.strong", "function"):
            s["syntax"][k]["font_weight"] = 500 if k == "function" else 600
    return s


def zed():
    return {
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": "Fixer", "author": "Jaisel",
        "themes": [{"name": n, "appearance": m, "style": zed_style(P[m], m == "dark")} for m, n in MODES],
    }


# ── VS Code ──────────────────────────────────────────────────────────────
def vscode_theme(c, mode, name):
    colors = {
        "focusBorder": c["line2"], "foreground": c["text2"], "descriptionForeground": c["muted"],
        "errorForeground": c["oxblood"], "selection.background": c["selection"],
        "icon.foreground": c["text2"], "widget.shadow": "#00000000", "sash.hoverBorder": c["line2"],
        "textLink.foreground": c["text"], "textLink.activeForeground": c["brass"],
        "textPreformat.foreground": c["tan"], "textBlockQuote.border": c["line2"],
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
        "list.errorForeground": c["oxblood"], "list.warningForeground": c["brass"],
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
        "editor.findMatchBackground": a(c["brass"], 0.35), "editor.findMatchHighlightBackground": a(c["brass"], 0.18),
        "editor.wordHighlightBackground": a(c["slate"], 0.15), "editor.wordHighlightStrongBackground": a(c["brass"], 0.18),
        "editorIndentGuide.background1": c["line"], "editorIndentGuide.activeBackground1": c["line2"],
        "editorWhitespace.foreground": c["line2"], "editorRuler.foreground": c["line"],
        "editorBracketMatch.background": a(c["brass"], 0.15), "editorBracketMatch.border": "#00000000",
        "editorBracketHighlight.foreground1": c["muted"], "editorBracketHighlight.foreground2": c["muted"],
        "editorBracketHighlight.foreground3": c["muted"],
        "editorError.foreground": c["oxblood"], "editorWarning.foreground": c["brass"],
        "editorInfo.foreground": c["slate"], "editorHint.foreground": c["muted"],
        "editorGutter.addedBackground": c["sage"], "editorGutter.modifiedBackground": c["slate"],
        "editorGutter.deletedBackground": c["oxblood"],
        "editorWidget.background": c["bg2"], "editorWidget.border": c["line"],
        "editorHoverWidget.background": c["bg2"], "editorHoverWidget.border": c["line"],
        "editorSuggestWidget.background": c["bg2"], "editorSuggestWidget.border": c["line"],
        "editorSuggestWidget.selectedBackground": c["bg3"], "editorSuggestWidget.highlightForeground": c["brass"],
        "peekView.border": c["line2"], "peekViewEditor.background": c["bg2"],
        "peekViewResult.background": c["bg2"], "peekViewTitle.background": c["bg2"],
        "input.background": c["bg2"], "input.border": c["line"], "input.foreground": c["text"],
        "input.placeholderForeground": c["faint"], "inputOption.activeBorder": c["brass"],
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
        "gitDecoration.modifiedResourceForeground": c["slate"], "gitDecoration.addedResourceForeground": c["sage"],
        "gitDecoration.untrackedResourceForeground": c["sage"], "gitDecoration.deletedResourceForeground": c["oxblood"],
        "gitDecoration.ignoredResourceForeground": c["faint"], "gitDecoration.conflictingResourceForeground": c["brass"],
        "notifications.background": c["bg2"], "notifications.border": c["line"],
        "menu.background": c["bg2"], "menu.selectionBackground": c["bg3"], "menu.border": c["line"],
        "minimap.background": c["bg1"],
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
        tok(["comment", "punctuation.definition.comment"], c["faint"], "italic"),
        tok(["keyword", "storage", "storage.type", "storage.modifier", "keyword.control"], c["text2"], ""),
        tok(["keyword.operator", "punctuation", "meta.brace", "punctuation.separator"], c["muted"]),
        tok(["entity.name.function", "support.function", "meta.function-call"], c["bright"]),
        tok(["entity.name.type", "entity.name.class", "support.type", "support.class", "entity.other.inherited-class",
             "entity.name.tag"], c["tan"]),
        tok(["string", "string.quoted", "markup.inline.raw"], c["sage"]),
        tok(["constant.character.escape", "string.regexp"], c["slate"]),
        tok(["constant.numeric", "constant.language", "constant.other", "support.constant",
             "variable.other.constant"], c["brass"]),
        tok(["variable", "variable.other", "meta.definition.variable"], c["text"]),
        tok(["variable.parameter"], c["text"], "italic"),
        tok(["variable.language", "variable.language.this", "variable.language.self"], c["plum"], "italic"),
        tok(["entity.other.attribute-name", "support.type.property-name", "meta.object-literal.key"], c["text2"]),
        tok(["entity.name.function.decorator", "meta.decorator", "punctuation.decorator"], c["plum"]),
        tok(["markup.heading", "entity.name.section"], c["bright"], "bold"),
        tok(["markup.italic"], c["text"], "italic"),
        tok(["markup.bold"], c["bright"], "bold"),
        tok(["markup.underline.link", "string.other.link"], c["slate"]),
        tok(["markup.quote"], c["muted"], "italic"),
        tok(["markup.inserted"], c["sage"]), tok(["markup.deleted"], c["oxblood"]),
        tok(["markup.changed"], c["slate"]),
        tok(["invalid"], c["oxblood"]),
    ]
    return {"name": name, "type": mode, "semanticHighlighting": True, "colors": colors, "tokenColors": tokens}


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
        write(os.path.join(ext, "themes", f"fixer-{m}.json"), json.dumps(vscode_theme(P[m], m, n), indent=2))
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
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("extension.vsixmanifest", manifest)
        for dp, _, fs in os.walk(ext):
            for f in fs:
                full = os.path.join(dp, f)
                z.write(full, os.path.relpath(full, root))
    return vsix


if __name__ == "__main__":
    shutil.rmtree(DIST, ignore_errors=True)
    for m, n in MODES:
        write(os.path.join(DIST, "ghostty", n), ghostty(P[m]))
    write(os.path.join(DIST, "zed", "fixer.json"), json.dumps(zed(), indent=2))
    print("vsix:", vscode_package(os.path.join(DIST, "vscode")))
    print("done")
