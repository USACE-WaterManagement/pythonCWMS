# Python CWMS installation

The old Jython installation script has been retired. Do not copy and paste
`install_python.py` from GitHub to install Python CWMS. The file remains at its
historical location so old bookmarks and written instructions do not break,
but it now only points to this guide and the latest release.

Python CWMS is now distributed as a signed, portable Windows environment:

1. Open the [latest Python CWMS release](https://github.com/USACE-WaterManagement/pythonCWMS/releases/latest).
2. Download `PythonCWMS-Installer.zip`.
3. Extract the installer ZIP to a temporary directory.
4. Double-click `Install-PythonCWMS.cmd`.
5. If an installation already exists, press Enter to replace it. The previous
   installation is retained as a timestamped backup.
6. Close open terminals and VS Code, then open a new terminal and run:

   ```bat
   pythonCWMS --version
   ```

The default installation directory is `C:\hec\python\pythonCWMS`. The
installer downloads the current portable environment, verifies its SHA-256
hash and RSA signature, extracts it, tests Python startup, and configures the
user `PYTHON_CWMS_HOME` and `PATH` environment variables.

To choose another short installation directory, open Command Prompt in the
extracted installer directory and run:

```bat
Install-PythonCWMS.cmd -InstallRoot "D:\Tools\pythonCWMS"
```

For an unattended replacement, use `Install-PythonCWMS.cmd -Force`.

## RTS CPython launcher

The RTS launcher is split into a reusable Jython 2.7 bridge and small entry
points:

- [`rts_cpython_bridge.py`](rts_cpython_bridge.py) contains CDA
  authentication, RTS context collection, CPython process execution, and the
  live output window.
- [`example_python_script_launcher.py`](example_python_script_launcher.py)
  provides the dropdown menu and editable arguments.
- [`example_direct_python_script_launcher.py`](example_direct_python_script_launcher.py)
  launches one configured script immediately for use with an RTS script
  button.

Together they provide:

- A menu of configured scripts with editable command-line arguments.
- Live, combined standard output and error output in a Swing window.
- Optional CDA endpoint, office, and OAuth credentials from the active RTS
  connection.
- An optional snapshot of the active watershed, forecast, run, and forecast
  time window.

The launcher uses RTS-specific classes and is not compatible with HEC-DSSVue.
It runs one child process at a time. Closing the output window does not stop a
running child process. To launch CPython from HEC-DSSVue instead, use the
separate [DSSVue launcher](#hec-dssvue-cpython-launcher).

### Prerequisites

1. Install Python CWMS using the instructions above.
2. Restart RTS after installation so it sees the new `PYTHON_CWMS_HOME` user
   environment variable.
3. Confirm that `%PYTHON_CWMS_HOME%\python.exe` exists.
4. Log in to a CDA connection in RTS before running an entry configured with
   `CDA_AUTH`.
5. Confirm that `rts_cpython_bridge.py` exists in the installed
   `jython_scripts` directory beside the `python` directory. To keep the
   bridge elsewhere, set the `RTS_CPYTHON_BRIDGE_HOME` user environment
   variable to that directory and restart RTS.

RTS evaluates button scripts as strings and does not automatically add the
entry-point file's directory to Jython's module search path. The entry points
therefore validate the configured bridge directory and add it to `sys.path`
before importing the bridge. Merely keeping the files beside each other is not
sufficient unless that directory is already on Jython's path.

### Configure scripts

Edit the `SCRIPTS` list near the top of the launcher. Each entry requires
`name` and `path`. An absolute `path` can be used by itself. A relative `path`
requires an absolute `script_directory` from which it will be resolved. The
`args`, `cda`, and `rts_context` options default to an empty string,
`CDA_NONE`, and `False`.

The recommended watershed layout stores CPython scripts under
`<watershed>\scripts\python`. This keeps them grouped with the watershed while
distinguishing them from the Jython entry points that RTS evaluates. The
directory is only an organization convention; the CPython scripts can also run
from a terminal or HEC-DSSVue. The example menu resolves that directory from
the watershed currently open in RTS:

```python
import os

from hec2.rts.script import RTS

watershed = RTS.getWatershed()
if watershed is None:
    raise RuntimeError("No RTS watershed is open")

SCRIPT_DIRECTORY = os.path.join(
    str(watershed.getProjectDirectory()),
    "scripts",
    "python",
)

SCRIPTS = [
    {
        "name": "Local DSS Utility",
        "path": "local_dss_utility.py",
        "script_directory": SCRIPT_DIRECTORY,
        "args": r'--file "C:\data\forecast.dss"',
        "cda": CDA_NONE,
        "rts_context": True,
    },
    {
        "name": "Authenticated CDA Job",
        "path": r"C:\code\jobs\store_data.py",
        "args": "--dry-run",
        "cda": CDA_AUTH,
        "rts_context": False,
    },
]
```

An absolute path remains appropriate when a script is shared outside the
watershed. A launcher that uses `SCRIPT_DIRECTORY` requires an open watershed
when it starts.

Use an empty string for `args` when a script takes no arguments. The launcher
splits the argument text using Windows-style quoting and passes an argument
list directly to CPython without invoking a shell. The launch dialog lets the
operator edit arguments for that run without changing the configured default.

Each child starts with its script directory as the working directory and uses
`%PYTHON_CWMS_HOME%\python.exe -u`. Standard error is merged into standard
output and streamed to the output window.

### Configure a one-click button

Copy and rename
[`example_direct_python_script_launcher.py`](example_direct_python_script_launcher.py)
for each dedicated RTS button. Edit its single `SCRIPT` dictionary using the
same fields shown above, then configure the RTS button to run that entry-point
file.

```python
import os
import sys

from hec2.rts.script import RTS

PYTHON_HOME_ENV = "PYTHON_CWMS_HOME"
BRIDGE_DIRECTORY_ENV = "RTS_CPYTHON_BRIDGE_HOME"
BRIDGE_DIRECTORY = os.environ.get(BRIDGE_DIRECTORY_ENV)
if not BRIDGE_DIRECTORY:
    BRIDGE_DIRECTORY = os.path.join(
        os.path.dirname(os.path.normpath(os.environ[PYTHON_HOME_ENV])),
        "jython_scripts",
    )
if BRIDGE_DIRECTORY not in sys.path:
    sys.path.insert(0, BRIDGE_DIRECTORY)

from rts_cpython_bridge import CDA_AUTH, launch_script

watershed = RTS.getWatershed()
if watershed is None:
    raise RuntimeError("No RTS watershed is open")

SCRIPT_DIRECTORY = os.path.join(
    str(watershed.getProjectDirectory()),
    "scripts",
    "python",
)

DOWNLOAD_DIRECTORY = os.path.join(os.environ["USERPROFILE"], "Downloads")

SCRIPT = {
    "name": "Daily Regulation Sheet",
    "path": os.path.join(
        SCRIPT_DIRECTORY,
        "daily_reg_sheet_python.py",
    ),
    "args": (
        'report --output-dir "{}" --no-log-file --open'.format(
            DOWNLOAD_DIRECTORY
        )
    ),
    "cda": CDA_AUTH,
    "rts_context": False,
}

launch_script(SCRIPT)
```

Clicking the button bypasses the dropdown and argument editor. The live output
window still opens so progress and errors remain visible. The direct entry
point and dropdown use the same bridge, including the one-child-process limit
and CDA credential handling. By default, `SCRIPT_DIRECTORY` is the
`scripts\python` directory under the active RTS watershed. Set it to another
absolute directory when the target CPython script is stored elsewhere.

### CDA access

Choose the least-privileged CDA mode needed by each script:

| Mode | Child environment | RTS requirement |
| --- | --- | --- |
| `CDA_NONE` | No CDA variables supplied by the launcher | None |
| `CDA_ENDPOINT` | `CDA_API_ROOT` and `OFFICE` | Active RTS CDA connection |
| `CDA_AUTH` | Endpoint and office plus `CDA_ACCESS_TOKEN`, `CDA_REFRESH_TOKEN`, `CDA_TOKEN_URL`, and `CDA_CLIENT_ID` | Authenticated OpenID RTS CDA connection |

For `CDA_AUTH`, the launcher refreshes the cached RTS OAuth token immediately
before starting CPython. The CPython script is responsible for reading the
environment and initializing its CDA client. For example:

```python
import os

import cwms

cwms.init_session(
    api_root=os.environ["CDA_API_ROOT"],
    token=os.environ.get("CDA_ACCESS_TOKEN"),
)

office_id = os.environ["OFFICE"]
```

If RTS does not have an active CDA source and data-access factory, the launcher
asks whether to run the script anyway. Choosing **No** cancels the launch.
Choosing **Yes** bypasses the CDA connection check for that run. The launcher
uses the active CDA source and cached OAuth context when they are still
available. If CDA context preparation fails, it reports the reason in the
output window and starts the child without CDA environment variables. This is
useful for scripts that are configured to fall back to another data source when
CDA requests fail.

Before constructing a child environment, the launcher removes all CDA and RTS
variables that it manages. It then adds only the capabilities requested by the selected entry, preventing a `CDA_NONE` or `CDA_ENDPOINT` script from
accidentally inheriting credentials from RTS.

`CDA_AUTH` gives the selected script and any processes it starts access to the current user's OAuth credentials. Configure only trusted scripts, and do not print tokens or a complete copy of the child environment. The launcher reports token lifetimes but does not display token values.

### RTS context

Set `rts_context` to `True` to provide `RTS_CONTEXT_JSON`, a versioned JSON
snapshot with this shape:

```json
{
  "version": 1,
  "watershed": {
    "name": "Example Watershed",
    "directory": "C:\\watersheds\\example",
    "time_zone": "America/Chicago"
  },
  "current_module": "Forecast",
  "active_forecast": {
    "name": "Example Forecast",
    "directory": "C:\\watersheds\\example\\forecast\\example",
    "dss_file": "C:\\watersheds\\example\\forecast\\example\\forecast.dss"
  },
  "active_run": {
    "name": "Run 1",
    "key": "..."
  },
  "selected_model_alternative": {
    "name": "Forecast",
    "program": "HEC-HMS",
    "f_part": "C1"
  },
  "time_window": {
    "startTime": "2026-11-01T00:00:00-05:00",
    "extractStartTime": "2026-11-01T06:00:00-06:00",
    "forecastTime": "2026-11-02T06:00:00-06:00",
    "endTime": "2026-11-05T06:00:00-06:00"
  }
}
```

Unavailable values remain `null`. Forecast, run, and time-window values are
only populated when the current RTS module is a forecast tab.

The same available values are also exported individually:

| Context | Environment variables |
| --- | --- |
| Watershed | `RTS_WATERSHED_NAME`, `RTS_WATERSHED_DIRECTORY`, `RTS_WATERSHED_TIME_ZONE` |
| Module | `RTS_CURRENT_MODULE` |
| Forecast | `RTS_ACTIVE_FORECAST`, `RTS_ACTIVE_FORECAST_DIRECTORY`, `RTS_ACTIVE_FORECAST_DSS` |
| Run | `RTS_ACTIVE_RUN`, `RTS_ACTIVE_RUN_KEY` |
| Selected model alternative | `RTS_SELECTED_MODEL_ALTERNATIVE`, `RTS_SELECTED_MODEL_ALTERNATIVE_PROGRAM`, `RTS_SELECTED_MODEL_ALTERNATIVE_F_PART` |
| Time window | `RTS_START_TIME`, `RTS_EXTRACT_START_TIME`, `RTS_FORECAST_TIME`, `RTS_END_TIME` |

Times are ISO-8601 values with a UTC offset in the watershed time zone. A
CPython script can load the full snapshot with:

```python
import json
import os

context = json.loads(os.environ["RTS_CONTEXT_JSON"])
```

When a model alternative is highlighted in the forecast tree, its DSS F-part
is available directly:

```python
import os

f_part = os.environ[
    "RTS_SELECTED_MODEL_ALTERNATIVE_F_PART"
]
```

The selected model alternative variables are omitted when the highlighted
forecast-tree node is not a model alternative.

### Troubleshooting

- `PYTHON_CWMS_HOME environment variable is not set`: restart RTS after
  installing Python CWMS, or verify the user environment variable.
- `Python executable not found`: verify that `PYTHON_CWMS_HOME` points to the
  directory containing `python.exe`, normally
  `C:\hec\python\pythonCWMS\python`.
- `RTS CPython bridge not found`: verify that the bridge is installed under
  `%PYTHON_CWMS_HOME%\..\jython_scripts`, or set
  `RTS_CPYTHON_BRIDGE_HOME` to its directory.
- `No RTS watershed is open`: open the target watershed before using a
  one-click launcher that resolves its script from the watershed directory.
- `This script requires an active RTS CDA connection`: select a CDA connection
  in RTS or change the entry to `CDA_NONE`.
- Changes to `rts_cpython_bridge.py` are not visible in an RTS session that
  already imported it: restart RTS to reload the bridge. Jython compiles the
  module automatically; do not manually generate a class file.
- Token or authentication errors: log out of CDA in RTS, log back in, and
  launch the script again.
- `Python script not found`: correct the absolute `path` in the selected
  `SCRIPTS` entry, or confirm that the relative script exists under the
  configured `script_directory` (by default,
  `<watershed>\scripts\python`).

The authenticated mode reads RTS's cached token provider through Java
reflection to avoid opening another interactive login. That implementation
detail may need updating when moving the launcher to a different RTS release.

## HEC-DSSVue CPython launcher

Use
[`example_dssvue_python_script_launcher.py`](example_dssvue_python_script_launcher.py)
to start a CPython script from HEC-DSSVue. This entry point is intentionally
separate from `rts_cpython_bridge.py` because DSSVue does not provide the RTS
watershed, forecast, and CDA authentication classes used by the bridge.

Edit `SCRIPT_DIRECTORY` to select the location of the CPython script. It does
not need to be in an RTS watershed:

```python
SCRIPT_DIRECTORY = r"C:\code\python-tools"
```

A DSSVue button can also launch a script stored under an RTS watershed without
opening that watershed in RTS. Configure the watershed path explicitly:

```python
SCRIPT_DIRECTORY = os.path.join(
    r"C:\watersheds\example",
    "scripts",
    "python",
)
```

If the CPython script and Jython launcher are stored together, use:

```python
SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
```

The example passes arguments as a list so directories containing spaces do not
require manual quoting. It waits for the child process and leaves standard
output and error attached to the DSSVue script console.

The DSSVue launcher inherits normal environment variables but does not copy
credentials or context from RTS. A CPython script that calls CDA must obtain
its own credentials, such as `CDA_ACCESS_TOKEN` or `CDA_API_KEY`, from its
environment or its normal authentication workflow. As with the RTS launchers,
restart DSSVue after installing Python CWMS so it can see
`PYTHON_CWMS_HOME`.
