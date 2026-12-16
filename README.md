# Fixer

A colour palette for code and prose. Dark mode is dyed wool on near-black, and light mode is ink on cream paper. It has eight hues, and each has a job.

Read [docs/PALETTE.md](docs/PALETTE.md) for the colours, the rules and the reasons.

## Files

- `palette.json` is the only source of colour.
- `generate.py` checks the palette, then builds every theme and the tables in the design document.
- `check.py` holds the rules. Run it alone to check the built VS Code themes.
- `color.py` has the colour maths. Everything uses the Python standard library only.
- `samples/` has files to open when you judge a change.

## Change a colour

1. Edit `palette.json`, and raise `version`.
2. Run `python3 generate.py`. It writes nothing if a rule fails.
3. Install the result.

## Install

- VS Code: `code --install-extension dist/fixer-theme-0.2.0.vsix --force`
- Ghostty: copy `dist/ghostty/` to `~/.config/ghostty/themes/`
- Zed: copy `dist/zed/fixer.json` to `~/.config/zed/themes/`
- Obsidian uses the `fixer` CSS snippet in each vault. Its colours are copied by hand and still match 0.1.

`finish.sh` is the one-time setup script for 0.1. It installs the 0.1 theme file, which is no longer in `dist/`.

Type: Söhne for interface, Tiempos Text for reading and writing, Berkeley Mono for code.
On the web, where those have no licence: Switzer, Newsreader, Commit Mono.
