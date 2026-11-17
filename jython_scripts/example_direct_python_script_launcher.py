# RTS Jython 2.7 one-click entry point for one external CPython script.
#
# The bridge is found beside Python CWMS by default. Set
# RTS_CPYTHON_BRIDGE_HOME to override its directory, then assign this file to
# an RTS script button.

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

# Keep watershed-owned CPython scripts separate from Jython entry points.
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
