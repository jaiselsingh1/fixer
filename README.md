<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/fixer-dark.svg">
  <img alt="Python code in Fixer" src="images/fixer-light.svg">
</picture>

# Fixer

Fixer is a colour palette for code and prose. Dark mode is dyed wool on near-black, and light mode is ink on cream paper. It has eight hues, and each has a job.

A script checks the contrast of every text colour, including code on selections, search matches and diffs. Read the [design document](docs/PALETTE.md) for the rules and reasons, or see the palette at [jaisel.env.pm/fixer](https://jaisel.env.pm/fixer).

## Apps

| App | Install |
|---|---|
| [VS Code](vscode) | Install the `.vsix` file from the [latest release](https://github.com/jaiselsingh1/fixer/releases/latest) |
| [Ghostty](ghostty) | Copy two files into `~/.config/ghostty/themes/` |
| [Zed](zed) | Copy one file into `~/.config/zed/themes/` |
| [Obsidian](obsidian) | Add one CSS snippet |
| [CSS and JSON](css) | Every colour as a variable or a value |

These are the apps I use. For any other, the palette is free to take and [CONTRIBUTING.md](CONTRIBUTING.md) explains how to port it.

## Colours

<!-- table:hues -->

| Hue | Job | Dark | Contrast | Light | Contrast |
| --- | --- | --- | --- | --- | --- |
| Oxblood | Errors, deletions | `#DE6E6D` | 5.7:1 | `#8D2632` | 8.0:1 |
| Rust | Numbers, constants, warnings | `#DC8E5D` | 7.0:1 | `#994823` | 5.9:1 |
| Brass | Functions, cursor, focus | `#D2AD60` | 8.6:1 | `#805E0B` | 5.6:1 |
| Moss | Strings | `#91AD6B` | 7.3:1 | `#4E6625` | 6.0:1 |
| Verdigris | Types, additions | `#65B5AD` | 7.6:1 | `#086962` | 6.1:1 |
| Slate | Keywords, links, info, modified | `#6AA1D0` | 6.6:1 | `#275E88` | 6.4:1 |
| Iris | Properties, attributes | `#9F90D0` | 6.4:1 | `#5B4B86` | 7.0:1 |
| Plum | `self` and `this`, decorators, escapes | `#CA80AA` | 6.2:1 | `#813F67` | 6.9:1 |

<!-- end -->

The contrast columns are WCAG 2 ratios against the editor background. The [design document](docs/PALETTE.md) has the backgrounds, borders and text colours.

![Every step of every hue](images/palette.svg)

## How it is built

`palette.json` is the only source of colour. `generate.py` checks it against the rules in `check.py`, then builds every theme, image and table in this repository. Both need Python 3.9 or later and no packages.

```sh
python3 generate.py
```

## Credits

Fixer takes its scale and its warm paper from [Flexoki](https://stephango.com/flexoki), and the idea of measured, matching modes from [Solarized](https://ethanschoonover.com/solarized/). The design document lists [everything it borrowed](docs/PALETTE.md#what-fixer-borrowed).

## Licence

[MIT](LICENSE)
