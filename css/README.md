# Fixer as CSS and JSON

`fixer.css` has every step, such as `--fixer-brass-400`, and every role, such as `--fixer-background`. The roles follow the system's dark or light setting. To choose one, set `data-theme` to `light` or `dark` on the `html` element.

```css
body {
  background: var(--fixer-background);
  color: var(--fixer-text);
}
```

`fixer.json` has the same values for scripts and other tools.
