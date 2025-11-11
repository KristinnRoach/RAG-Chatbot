# Desktop App Installation

Quick guide to set up the native desktop app (no browser required).

## Install PyWebView

```bash
# Activate your virtual environment first
startvenv  # or: source venv/bin/activate

# Install pywebview
pip install pywebview
```

## Run Desktop App

```bash
python app_desktop.py
```

The app will open in a native window instead of your browser.

## macOS Note

On first run, macOS may ask for permissions. Click "Allow" when prompted.

## Troubleshooting

**"Module not found: webview"**

- Make sure you installed pywebview: `pip install pywebview`
- Verify you're in the virtual environment: `which python` should show `venv/bin/python`

**Window doesn't open**

- Wait a few seconds for the server to start
- Check if port 8000 is already in use: `lsof -i :8000`

**Blank window**

- The server might need more time to start
- Try increasing the `time.sleep(3)` value in `app_desktop.py`

## Creating a Launcher

You can also create an Automator app that runs `python app_desktop.py` for a true double-click experience. See [EXECUTABLES.md](EXECUTABLES.md) for details.
