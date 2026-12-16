# Contributing

## Port Fixer to another app

You may port Fixer to any app. Credit Fixer and link to this repository.

1. Take the colours from [css/fixer.json](css/fixer.json), which has every value in both modes.
2. Follow the [roles and syntax tables](docs/PALETTE.md#roles). If the app has fewer categories, keep strings, functions, types and comments distinct first.
3. Keep fills behind text at 10% opacity or less. Use a border if a match must stand out.
4. Keep the port in your own repository, and open a pull request that adds a link to the README.

To have the port rebuilt with every palette change, add a builder function to `generate.py` and an app folder with a short README instead.

## Change a colour

1. Edit `palette.json`. Do not edit the theme files, because the next build overwrites them.
2. Run `python3 generate.py`. It needs Python 3.9 or later and no packages. It writes nothing if a rule fails.
3. Open the files in `samples/` in both modes and look at them.
4. Commit the rebuilt files with your change. The check on GitHub fails if they are out of date.

If a rule blocks a change you think is right, say so in the pull request. Do not lower the rule in the same change.
