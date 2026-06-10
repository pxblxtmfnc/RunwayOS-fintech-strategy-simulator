# Deploying RunwayOS on Streamlit Community Cloud

RunwayOS deploys directly from GitHub to Streamlit Community Cloud with no build steps,
no secrets, and no environment variables.

---

## Prerequisites

- A GitHub account with the RunwayOS repository pushed to it.
- A Streamlit Community Cloud account (free at [streamlit.io/cloud](https://streamlit.io/cloud)).

---

## Deployment steps

### 1. Push the repository to GitHub

Make sure your local `main` branch is pushed:

```bash
git push origin main
```

Confirm `requirements.txt` and `streamlit_app.py` are present at the repository root.

### 2. Sign in to Streamlit Community Cloud

Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account.

### 3. Create a new app

Click **New app** (top-right).

### 4. Configure the app

| Field | Value |
|---|---|
| Repository | Your GitHub repository (e.g. `username/fintech-strategy-simulator`) |
| Branch | `main` |
| Main file path | `streamlit_app.py` |

### 5. Advanced settings (Python version)

Open **Advanced settings** and select **Python 3.13**.

> Python 3.14 may not be available on Streamlit Cloud yet. The RunwayOS codebase
> is fully compatible with Python 3.13 — no code changes are needed.

### 6. Deploy

Click **Deploy**. Streamlit Cloud will:

1. Clone the repository.
2. Install dependencies from `requirements.txt`.
3. Launch `streamlit_app.py`.

Deployment takes approximately one to three minutes on first run.

### 7. Open the app

Once the status indicator turns green, click the generated `*.streamlit.app` URL to open
the live app.

### 8. Test all tabs

Work through the post-deployment checklist below before sharing the URL.

---

## Post-deployment checklist

- [ ] Overview tab loads without errors
- [ ] Key metrics (runway, LTV:CAC, funding required) display correctly
- [ ] Strategic insights section renders
- [ ] Forecast tab loads
- [ ] Forecast line charts render (cash runway, revenue, customer growth)
- [ ] Forecast data table displays
- [ ] Forecast CSV download works
- [ ] Scenarios tab loads
- [ ] Built-in scenarios (Conservative, Base, Aggressive, Survival) render
- [ ] Custom scenario controls are visible and interactive
- [ ] Scenario bar charts render
- [ ] Scenario CSV download works
- [ ] Strategy Memo tab loads and displays the full memo text
- [ ] README chart images render correctly on the GitHub repository page
- [ ] No red Streamlit error banners appear on any tab

---

## Troubleshooting

### Missing dependency

**Symptom:** `ModuleNotFoundError` in the Streamlit Cloud logs.

**Fix:** Add the missing package to `requirements.txt`, commit, and push. Streamlit Cloud
redeploys automatically on every push to the configured branch.

---

### Wrong entrypoint selected

**Symptom:** App shows a blank page or "file not found" error immediately after deploy.

**Fix:** In the app settings (three-dot menu → **Settings**), confirm the main file path
is `streamlit_app.py` (not `app.py`, which is the terminal-only entry point).

---

### Python version mismatch

**Symptom:** `SyntaxError` or `ImportError` during startup, or a message about an
unsupported Python feature.

**Fix:** In app settings → **Advanced** → **Python version**, select **Python 3.13**.
The RunwayOS source code does not use any Python 3.14-exclusive features and runs
correctly on 3.13.

---

### App works locally but fails on Streamlit Cloud

**Common causes:**

- A package is installed locally but missing from `requirements.txt`.
- A file is referenced by an absolute local path (e.g. `C:\Users\...`).
- A Windows-only path separator (`\`) is used instead of `pathlib.Path` or `/`.

**Fix:** Review the Streamlit Cloud logs (expand the error banner or open **Manage app →
Logs**). RunwayOS uses `pathlib.Path` throughout and has no hardcoded paths.

---

### Relative path errors

**Symptom:** `FileNotFoundError` for a file that exists in the repository.

**Fix:** Streamlit Cloud runs the app from the repository root. All file references in
RunwayOS use `pathlib.Path` relative to the project root, so this should not occur.
If you have added custom code, ensure paths use `Path(__file__).parent` rather than
hardcoded strings.

---

### Windows backslash paths

**Symptom:** `FileNotFoundError` when referencing `docs\assets\` or similar paths.

**Fix:** Replace `"docs\\assets\\file.png"` with `Path("docs") / "assets" / "file.png"`.
RunwayOS does not have this issue in its current codebase.

---

### Matplotlib issue

**Symptom:** `UserWarning: Matplotlib is currently using agg` or a display-related error.

**Context:** Matplotlib is listed in `requirements.txt` for `scripts/generate_readme_assets.py`
(a local-only script). It is not used at runtime by the Streamlit app. This warning is
harmless and will not affect the deployed app.

---

### Plotly issue

**Symptom:** Charts do not render or show a blank area.

**Fix:** Confirm `plotly` is present in `requirements.txt`. If charts render locally but
not on cloud, try clearing the browser cache (Ctrl+Shift+R / Cmd+Shift+R) or opening the
app in a private window.

---

### Browser cache or stale deployment

**Symptom:** The live app does not reflect recent changes after a push.

**Fix:** Hard-refresh the browser (Ctrl+Shift+R / Cmd+Shift+R). If the Streamlit Cloud
dashboard shows the latest commit but the app still looks stale, click **Reboot app**
from the three-dot menu.
