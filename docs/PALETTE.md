# Fixer palette

Fixer is a colour palette for code and prose, with a dark mode on near-black and a light mode on cream paper. It has eight hues and one neutral. Each hue has 13 steps.

Version 0.1 had a mood but no method. I picked its colours one at a time. Two of its six accents were nearly the same hue, and its comments had a contrast of 3.8:1 in dark mode and 3.4:1 in light mode. Version 0.2 keeps the mood and replaces the picking with rules that a script checks.

## The hues and their jobs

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

The contrast columns are WCAG 2 ratios against the editor background.

Brass is the signature. It marks functions, the cursor, the active tab and search matches.

Oxblood never colours ordinary syntax. When oxblood appears in a file, something is wrong or something was removed.

## Design rules

`check.py` measures every rule below in both modes. `generate.py` runs the checks first and writes nothing if one fails.

1. Code, comments and terminal text have a contrast of at least 4.5:1 on the editor background. Body text has at least 7:1.
2. Interface text has at least 4.5:1 on its own background. Line numbers and disabled text have at least 3:1.
3. Code keeps 4.5:1 on the selection, the current line, search matches and diffs. The script blends transparent fills before it measures them.
4. Every pair of hues is at least 0.07 apart in Oklab.
5. Added and deleted, and error and warning, stay at least 0.05 apart when the script simulates red-green colour blindness.
6. The selection is at least 0.045 away from the page in Oklab. Without this rule, rule 3 would favour a selection nobody can see.

These are the closest calls in the current build.

<!-- table:checks -->

| Mode | Rule | Closest call | Measured | Floor |
| --- | --- | --- | --- | --- |
| Dark | 1 body text | editor.foreground | 14.28 | 7.0 |
| Dark | 1 code | markup.deleted | 5.71 | 4.5 |
| Dark | 1 terminal | terminal.ansiRed | 5.71 | 4.5 |
| Dark | 2 interface | errorForeground on editorWidget.background | 5.48 | 4.5 |
| Dark | 2 quiet | editorLineNumber.foreground on editor.background | 3.00 | 3.0 |
| Dark | 3 code on fill | markup.deleted on diffEditor.insertedTextBackground | 4.67 | 4.5 |
| Dark | 4 apart | slate / iris | 0.077 | 0.07 |
| Dark | 5 colour blind | error / warning, deutan | 0.057 | 0.05 |
| Dark | 6 selection seen | editor.selectionBackground | 0.079 | 0.045 |
| Light | 1 body text | editor.foreground | 16.40 | 7.0 |
| Light | 1 code | entity.name.function | 5.56 | 4.5 |
| Light | 1 terminal | terminal.ansiYellow | 5.56 | 4.5 |
| Light | 2 interface | list.highlightForeground on quickInputList.focusBackground | 5.00 | 4.5 |
| Light | 2 quiet | activityBar.inactiveForeground on activityBar.background | 3.10 | 3.0 |
| Light | 3 code on fill | entity.name.function on diffEditor.removedTextBackground | 4.51 | 4.5 |
| Light | 4 apart | rust / brass | 0.077 | 0.07 |
| Light | 5 colour blind | error / warning, deutan | 0.072 | 0.05 |
| Light | 6 selection seen | editor.selectionBackground | 0.047 | 0.045 |

<!-- end -->

## Scales

The scales are built in OKLCH, a colour space where equal steps in lightness look roughly equal. Each hue has two hand-tuned anchors. Step 400 is the dark mode accent and step 600 is the light mode accent. The script computes the other steps. If a screen cannot show a computed colour, the script lowers its saturation and keeps its lightness and hue.

<!-- table:scales -->

| Step | Neutral | Oxblood | Rust | Brass | Moss | Verdigris | Slate | Iris | Plum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | `#F7F1E3` | `#FFEDEC` | `#FDEFE7` | `#F7F1E5` | `#EFF4E9` | `#E9F5F3` | `#EAF3FB` | `#F2F0FB` | `#FBEEF4` |
| 100 | `#F1EBDA` | `#FFDFDD` | `#FAE2D5` | `#F1E7D2` | `#E3ECD9` | `#D8EDEA` | `#DBEAF8` | `#E9E5F8` | `#F7E0EC` |
| 150 | `#EAE2D1` | `#FECFCC` | `#F7D4C0` | `#EADBBC` | `#D5E2C6` | `#C5E4E0` | `#C8E0F4` | `#DED8F5` | `#F3D1E3` |
| 200 | `#DED7C5` | `#FFBCB8` | `#F4C4A8` | `#E2CDA2` | `#C6D7B0` | `#AEDAD4` | `#B4D4F0` | `#D1C9F0` | `#EEC0D9` |
| 300 | `#BDB7A8` | `#F29491` | `#EAA880` | `#DBBD80` | `#ABC28C` | `#88C8C1` | `#8DBBE2` | `#B8ACE2` | `#DD9FC2` |
| 400 | `#9D988B` | `#DE6E6D` | `#DC8E5D` | `#D2AD60` | `#91AD6B` | `#65B5AD` | `#6AA1D0` | `#9F90D0` | `#CA80AA` |
| 500 | `#8D897D` | `#B54B4F` | `#BA6A3F` | `#A8853A` | `#6F8848` | `#3D8E87` | `#497FAB` | `#7C6CAA` | `#A55F88` |
| 600 | `#666257` | `#8D2632` | `#994823` | `#805E0B` | `#4E6625` | `#086962` | `#275E88` | `#5B4B86` | `#813F67` |
| 700 | `#4A4740` | `#7B1F29` | `#7E3513` | `#664A00` | `#3E5319` | `#005751` | `#1C4D73` | `#4C3D72` | `#6D3156` |
| 800 | `#383633` | `#651E25` | `#5F280E` | `#4D3600` | `#314115` | `#044440` | `#183E5B` | `#3D325B` | `#562844` |
| 850 | `#292826` | `#511A1E` | `#4C210E` | `#3E2C03` | `#273412` | `#093733` | `#153248` | `#312949` | `#452136` |
| 900 | `#21201E` | `#3E1618` | `#3A1A0D` | `#2F2206` | `#1F2810` | `#0B2A27` | `#122637` | `#262037` | `#351A2A` |
| 950 | `#1A1918` | `#2C1213` | `#2A150C` | `#221A08` | `#171E0E` | `#0C1F1D` | `#0F1C28` | `#1C1828` | `#26151F` |

<!-- end -->

Five colours sit outside the scales and have names.

<!-- table:named -->

| Name | Value |
| --- | --- |
| Night | `#0F0F0E` |
| Cloth | `#151514` |
| Bone | `#E8E3D8` |
| Ink | `#1A1917` |
| Paper | `#FCF7E8` |

<!-- end -->

## Roles

Themes refer to roles, not to hex values. Both modes have the same roles.

<!-- table:roles -->

| Role | Use | Dark | Light |
| --- | --- | --- | --- |
| `bg0` | Side panels, title bar, status bar | `#0F0F0E` | `#F7F1E3` |
| `bg1` | Editor and terminal background | `#151514` | `#FCF7E8` |
| `bg2` | Popups, inputs, hover | `#1A1918` | `#F7F1E3` |
| `bg3` | Selected list item | `#21201E` | `#F1EBDA` |
| `line` | Borders | `#292826` | `#EAE2D1` |
| `line2` | Strong borders | `#383633` | `#DED7C5` |
| `faint` | Line numbers, disabled text | `#666257` | `#8D897D` |
| `muted` | Labels, punctuation | `#9D988B` | `#666257` |
| `comment` | Comments | `#9D988B` | `#666257` |
| `text2` | Secondary text | `#BDB7A8` | `#4A4740` |
| `text` | Body text | `#E8E3D8` | `#1A1917` |
| `bright` | Emphasis | `#F7F1E3` | `#0F0F0E` |
| `selection` | Selected text background | `#2F2206` | `#F1E7D2` |

<!-- end -->

No single step reads well on both backgrounds. The light accents are 0.22 to 0.26 darker in OKLCH lightness than the dark ones, with a similar saturation.

## Syntax

| Code | Colour | Reason |
|---|---|---|
| Keywords | Slate | Keywords are frequent and predictable, so they get a cool hue that recedes |
| Functions and methods | Brass | Names of actions are what people scan for |
| Types, classes, modules | Verdigris | It is cool where brass is warm, so types and calls separate at a glance |
| Strings | Moss | Green strings are the convention in most themes |
| Numbers, constants, enum members | Rust | Literal values stand out from names |
| Properties and attributes | Iris | It separates `self.stiffness` from a local variable |
| `self`, `this`, decorators, escapes, regular expression syntax | Plum | These are language machinery inside ordinary code |
| Variables and parameters | Body text | They are most of the code, so colouring them would leave nothing plain |
| Punctuation and operators | Muted neutral | They matter less than the names around them |
| Comments | Muted neutral, italic | Comments are writing, so they get readable contrast |

VS Code colours code twice, first with a grammar and then with a language server. The theme defines both so that they agree. A language server can still disagree with the table. Pylance, for example, colours a method marked `@property` as a property.

Additions are verdigris, not moss. Moss and oxblood looked almost identical in the simulation of red-green colour blindness. Verdigris contains enough blue to stay distinct.

## What Fixer borrowed

- [Flexoki](https://stephango.com/flexoki): the 50 to 950 scale, the 400 and 600 steps for dark and light, and warm paper as a starting point.
- [Solarized](https://ethanschoonover.com/solarized/): the same roles in both modes, with lightness set by measurement.
- [Radix Colors](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale): a defined job for each step.
- [Modus themes](https://protesilaos.com/emacs/modus-themes): contrast as a tested requirement, and attention to colour blindness in diffs.
- [Alabaster](https://tonsky.me/blog/syntax-highlighting/): readable comments and plain variables.

Fixer differs from Flexoki in three ways. Its accents are less saturated. It sets a contrast floor for every accent, while Flexoki's light yellow has a contrast of 3.4:1 on its paper. Its light background, `#FCF7E8`, is between Flexoki's `#FFFCF0` and Solarized's `#FDF6E3` in warmth.

## Limits

- The target is 4.5:1, not the 7:1 that Modus uses.
- Rule 5 covers two pairs of colours. Other pairs may look alike to a colour-blind reader.
- Rule 5 covers red-green colour blindness only.
- Terminal programs choose their own colours. `git diff` in a terminal uses moss for additions, because moss is the terminal's green.

## Porting to another app

1. Use the hex values in the roles table. Do not mix your own steps.
2. Put code on the editor background, and side panels on the side panel colour.
3. Follow the syntax table. If the app has fewer categories, keep strings, functions, types and comments distinct first.
4. Keep fills behind text at 10% opacity or less, and use a border if a match must stand out.
5. Add a builder function to `generate.py` so the port is rebuilt with everything else.

## Changelog

- **0.2.0, 16 December 2026.** Eight hues with 13 steps each, cream light mode, checked contrast, new syntax mapping, language server colours, and diff, merge, testing and chart colours.
- **0.1.0, 16 December 2026.** First version, with six hand-picked accents.
