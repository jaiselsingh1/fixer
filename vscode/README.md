# Fixer for VS Code

1. Download `fixer-theme-1.0.0.vsix` from the [latest release](https://github.com/jaiselsingh1/fixer/releases/latest).
2. In VS Code, open the Extensions view, then the `...` menu, and choose "Install from VSIX".
3. Open the command palette, run "Preferences: Color Theme", and choose Fixer Dark or Fixer Light.

To follow the system setting, add this to `settings.json`:

```json
{
  "window.autoDetectColorScheme": true,
  "workbench.preferredDarkColorTheme": "Fixer Dark",
  "workbench.preferredLightColorTheme": "Fixer Light"
}
```
