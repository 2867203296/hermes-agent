# Windows Python Path Fix

When running Python from git-bash on this Windows system:

- `python` → resolves to Windows Store stub (exit code 49, no output)
- `python3` → does not exist

**Correct Python path** (find with `uv python find`):
```
/d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe
```

**Use in scripts and hooks.json**:
```json
{
  "command": "/d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe ~/.hermes/hooks/pre_tool.py"
}
```

**Verify**:
```bash
/d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe --version
# Python 3.11.15
```

## Related Pitfalls

- `uv pip install` fails with "externally managed" — Python is uv-managed, use `uv tool install` or create a venv
- `uv tool install` defaults to `C:\Users\...\AppData\Roaming\uv\tools` — override with `UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` env vars pointing to D drive

## CRITICAL: Installing packages into Hermes venv

**NEVER use `uv pip install <pkg> --system`** on this machine. The uv-managed Python rejects `--system`,
and the command silently fails (exit 0 but nothing installed). This wastes time and confuses the user.

**ALWAYS install into the Hermes venv explicitly:**

```bash
# CORRECT — pin to venv python
uv pip install <package> --python "D:/Hermes/hermes-agent/.venv/Scripts/python.exe"

# Or activate venv first, then install
source /d/Hermes/hermes-agent/.venv/Scripts/activate
uv pip install <package>
```

**Verify after install:**
```bash
/d/Hermes/hermes-agent/.venv/Scripts/python.exe -c "import <package>; print(<package>.__version__)"
```

**Hermes venv location:** `D:/Hermes/hermes-agent/.venv/`
**Venv Python:** `D:/Hermes/hermes-agent/.venv/Scripts/python.exe`
**Venv pip:** `D:/Hermes/hermes-agent/.venv/Scripts/pip.exe`

This applies to ALL packages Hermes needs (faster-whisper, torch, etc.) — always target the venv.

