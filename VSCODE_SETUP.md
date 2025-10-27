# VS Code Setup Guide

## Recommended VS Code Settings

Create `.vscode/settings.json` in project root (optional):

```json
{
  "terminal.integrated.defaultProfile.windows": "PowerShell",
  "files.autoSave": "afterDelay",
  "editor.formatOnSave": true,
  "python.linting.enabled": true,
  "javascript.updateImportsOnFileMove.enabled": "always"
}
```

## Recommended Extensions

1. **Python** (ms-python.python)
2. **ESLint** (dbaeumer.vscode-eslint)
3. **Prettier** (esbenp.prettier-vscode)
4. **Live Server** (ritwickdey.liveserver)
5. **Thunder Client** (rangav.vscode-thunder-client)

## Terminal Shortcuts

- **New Terminal:** `Ctrl + Shift + ` `
- **Split Terminal:** `Ctrl + Shift + 5`
- **Close Terminal:** `Ctrl + W` (when focused)
- **Switch Terminal:** `Ctrl + PageUp/PageDown`
- **Clear Terminal:** Type `cls` or `clear`

## Debugging

### Debug Collector (Node.js)

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "node",
      "request": "launch",
      "name": "Debug Collector",
      "program": "${workspaceFolder}/collector/index.js",
      "cwd": "${workspaceFolder}/collector"
    }
  ]
}
```

### Debug Backend (Python)

Add to `.vscode/launch.json`:

```json
{
  "type": "python",
  "request": "launch",
  "name": "Debug Backend",
  "module": "uvicorn",
  "args": [
    "app.main:app",
    "--reload",
    "--host",
    "0.0.0.0",
    "--port",
    "8000"
  ],
  "cwd": "${workspaceFolder}/backend"
}
```
