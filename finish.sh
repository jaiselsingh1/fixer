#!/bin/bash
# Fixer: install the VS Code theme and settings, then build, commit and push the site.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "== VS Code"
CODE_BIN="$(command -v code || echo '/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code')"
"$CODE_BIN" --install-extension "$HERE/dist/fixer-theme-0.1.0.vsix" --force >/dev/null && echo "theme: installed"
SETTINGS="$HOME/Library/Application Support/Code/User/settings.json"
mkdir -p "$(dirname "$SETTINGS")"; [ -f "$SETTINGS" ] || echo '{}' > "$SETTINGS"
cp "$SETTINGS" "$SETTINGS.bak-fixer"
/usr/bin/python3 - "$SETTINGS" <<'PY'
import json, re, sys
p = sys.argv[1]; raw = open(p).read()
out, i, n, ins = [], 0, len(raw), False
while i < n:  # strip JSONC comments outside strings
    c = raw[i]
    if ins:
        out.append(c)
        if c == '\\': out.append(raw[i+1]); i += 2; continue
        if c == '"': ins = False
        i += 1; continue
    if c == '"': ins = True; out.append(c); i += 1; continue
    if raw.startswith('//', i): j = raw.find('\n', i); i = n if j < 0 else j; continue
    if raw.startswith('/*', i): i = raw.find('*/', i) + 2; continue
    out.append(c); i += 1
s = json.loads(re.sub(r',(\s*[}\]])', r'\1', ''.join(out)) or '{}')
s.update({
    "workbench.colorTheme": "Fixer Dark",
    "window.autoDetectColorScheme": True,
    "workbench.preferredDarkColorTheme": "Fixer Dark",
    "workbench.preferredLightColorTheme": "Fixer Light",
    "editor.fontFamily": "'Berkeley Mono', 'TX-02', 'SF Mono', Menlo, monospace",
    "editor.fontSize": 13,
    "editor.lineHeight": 1.6,
    "editor.fontLigatures": False,
    "editor.fontWeight": "normal",
    "editor.cursorBlinking": "solid",
    "editor.renderLineHighlight": "line",
    "terminal.integrated.fontFamily": "'Berkeley Mono', 'SF Mono', Menlo, monospace",
    "terminal.integrated.fontSize": 13,
    "terminal.integrated.lineHeight": 1.15,
    "markdown.preview.fontFamily": "'Tiempos Text', 'Newsreader', Georgia, serif",
    "markdown.preview.fontSize": 16,
    "markdown.preview.lineHeight": 1.6,
})
json.dump(s, open(p, 'w'), indent=2)
print("settings: written (backup: settings.json.bak-fixer)")
PY

echo "== Site"
cd "$HOME/Documents/jaiselsingh1.github.io"
npx quartz build >/tmp/quartz-build.log 2>&1 && echo "build: ok" || { echo "build: FAILED"; tail -20 /tmp/quartz-build.log; exit 1; }
git add quartz.config.ts quartz/util/theme.ts quartz/styles/custom.scss \
  quartz/components/Home.tsx quartz/components/styles/home.scss content/index.md
git diff --cached --quiet && echo "commit: already made" || { git commit -q -m "Set the site in the Fixer palette and pare the home page back" && echo "commit: ok"; }
git pull --rebase -q && echo "pull: ok"
git push -q && echo "push: ok"
git log --oneline -3
echo "== DONE"
