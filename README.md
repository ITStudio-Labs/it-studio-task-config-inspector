# IT Studio Task Config Inspector

Check VS Code tasks and launch JSONC files for missing input references, duplicated labels, unknown task dependencies, and invalid pre-launch task links.

[![More free tools](https://img.shields.io/badge/More%20free%20tools-itstudiosoft.com-2678dd?style=for-the-badge)](https://itstudiosoft.com)

Made by **IT Studio Soft**. Want ready-to-use apps for your business? See our programs at [itstudiosoft.com](https://itstudiosoft.com).

![Screenshot](docs/screenshot.png)

## Run
Python 3.10+; Tkinter optional for GUI. No server, account or telemetry.

Windows: double-click `start-windows.bat` after installing Python. Other platforms: `python app.py --gui`.

CLI:

```sh
python app.py --tasks .vscode/tasks.json --launch .vscode/launch.json
```

Inputs are read-only; any requested output is created at a new path only. JSON reports may contain local paths or identifiers: review before sharing. CLI exit codes: 0 completed, 1 input/error, 2 findings where applicable.

## Scope and limitations
Static checker for explicit workspace labels; tasks contributed dynamically by extensions can produce false positives. Does not evaluate substitutions, launch commands, or inspect external workspaces.

## Tests
`python -m unittest discover -s tests -v`

## Motivation / reference
https://github.com/microsoft/vscode/issues/154802

## License
MIT — IT Studio. Unofficial independent utility; not affiliated with any referenced product.
