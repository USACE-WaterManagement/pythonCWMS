# RTS Jython 2.7 one-click entry point for one external CPython script.
#
# Set BRIDGE_DIRECTORY to the directory containing rts_cpython_bridge.py, then
# assign this file to an RTS script button.

import os
import sys

from hec2.rts.script import RTS


PYTHON_HOME_ENV = "PYTHON_CWMS_HOME"
BRIDGE_DIRECTORY_ENV = "RTS_CPYTHON_BRIDGE_HOME"
BRIDGE_DIRECTORY = os.environ.get(BRIDGE_DIRECTORY_ENV)
if not BRIDGE_DIRECTORY:
    python_home = os.environ.get(PYTHON_HOME_ENV)
    if not python_home:
        raise RuntimeError(
            "%s environment variable is not set" % PYTHON_HOME_ENV
        )
    BRIDGE_DIRECTORY = os.path.join(
        os.path.dirname(os.path.normpath(python_home)),
        "jython_scripts",
    )
BRIDGE_PATH = os.path.join(
    BRIDGE_DIRECTORY,
    "rts_cpython_bridge.py",
)

if not os.path.isfile(BRIDGE_PATH):
    raise RuntimeError(
        "RTS CPython bridge not found: %s. Set %s or edit "
        "BRIDGE_DIRECTORY in this launcher."
        % (BRIDGE_PATH, BRIDGE_DIRECTORY_ENV)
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
)

SCRIPT = {
    "name": "Daily Regulation Sheet",
    "path": os.path.join(SCRIPT_DIRECTORY, "daily_reg_sheet.py"),
    "args": "report --open",
    "cda": CDA_AUTH,
    "rts_context": False,
}


launch_script(SCRIPT)
