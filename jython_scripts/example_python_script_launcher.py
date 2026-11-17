# RTS Jython 2.7 menu for launching configured external CPython scripts.
#
# The bridge is found beside Python CWMS by default. Set
# RTS_CPYTHON_BRIDGE_HOME to override its directory.

import os
import sys

from java.awt import GridLayout
from java.awt.event import ActionListener
from java.lang import Runnable
from javax.swing import (
    JComboBox,
    JLabel,
    JOptionPane,
    JPanel,
    JTextField,
    SwingUtilities,
)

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

from rts_cpython_bridge import (
    CDA_AUTH,
    CDA_ENDPOINT,
    CDA_NONE,
    is_script_running,
    launch_script,
)


# Per-script options:
#   cda=CDA_NONE      Do not pass CDA settings or credentials.
#   cda=CDA_ENDPOINT  Pass CDA_API_ROOT and OFFICE only.
#   cda=CDA_AUTH      Refresh, then pass RTS OAuth access/refresh credentials.
#   rts_context=True  Pass a snapshot of the current watershed/forecast/run.
#   script_directory  Absolute base directory for a relative path.
watershed = RTS.getWatershed()
if watershed is None:
    raise RuntimeError("No RTS watershed is open")

# Keep watershed-owned CPython scripts separate from Jython entry points.
SCRIPT_DIRECTORY = os.path.join(
    str(watershed.getProjectDirectory()),
    "scripts",
    "python",
)

SCRIPTS = [
    {
        "name": "Get MN DNR Data",
        "path": "get_mndnr.py",
        "script_directory": SCRIPT_DIRECTORY,
        "args": "-d 1",
        "cda": CDA_AUTH,
        "rts_context": False,
    },
    {
        "name": "Get MN DNR Data - Selected Locations",
        "path": "get_mndnr.py",
        "script_directory": SCRIPT_DIRECTORY,
        "args": "-d 3 -l TMCM5 SPFM5",
        "cda": CDA_AUTH,
        "rts_context": False,
    },
    {
        "name": "Upload BLOB",
        "path": (
            r"C:\code\CWMS-data-acquisition-python"
            r"\src\upload_blob.py"
        ),
        "args": r'--file "C:\data\example.pdf"',
        "cda": CDA_AUTH,
        "rts_context": False,
    },
]

# Examples for additional entries:
#
# CPython scripts stored with the watershed use SCRIPT_DIRECTORY:
# {
#     "name": "Local DSS Utility",
#     "path": "local_dss_utility.py",
#     "script_directory": SCRIPT_DIRECTORY,
#     "args": "",
#     "cda": CDA_NONE,
#     "rts_context": True,
# }
#
# Public/read-only CDA script that needs only the selected endpoint and office:
# {
#     "name": "CDA Catalog",
#     "path": r"C:\code\tools\cda_catalog.py",
#     "args": "",
#     "cda": CDA_ENDPOINT,
#     "rts_context": False,
# }


def describe_script_context(script):
    """Return a short description of a script's requested capabilities."""
    parts = ["CDA: %s" % script.get("cda", CDA_NONE)]
    parts.append(
        "RTS context: %s"
        % ("yes" if script.get("rts_context", False) else "no")
    )
    return " | ".join(parts)


class ScriptSelectionListener(ActionListener):
    def __init__(self, selector, argument_field, context_field):
        self.selector = selector
        self.argument_field = argument_field
        self.context_field = context_field

    def actionPerformed(self, event):
        index = self.selector.getSelectedIndex()
        script = SCRIPTS[index]
        self.argument_field.setText(script.get("args", ""))
        self.context_field.setText(describe_script_context(script))


def show_launcher():
    if not SCRIPTS:
        JOptionPane.showMessageDialog(
            None,
            "No scripts are configured.",
            "Python Launcher",
            JOptionPane.ERROR_MESSAGE,
        )
        return

    if is_script_running():
        JOptionPane.showMessageDialog(
            None,
            "A Python job launched by this tool is already running.",
            "Python Launcher",
            JOptionPane.WARNING_MESSAGE,
        )
        return

    selector = JComboBox()
    for script in SCRIPTS:
        selector.addItem(script["name"])

    argument_field = JTextField(SCRIPTS[0].get("args", ""), 70)
    context_field = JTextField(describe_script_context(SCRIPTS[0]), 70)
    context_field.setEditable(False)
    selector.addActionListener(
        ScriptSelectionListener(selector, argument_field, context_field)
    )

    panel = JPanel(GridLayout(0, 1, 5, 5))
    panel.add(JLabel("Python script:"))
    panel.add(selector)
    panel.add(JLabel("Injected context:"))
    panel.add(context_field)
    panel.add(JLabel("Arguments:"))
    panel.add(argument_field)

    choice = JOptionPane.showConfirmDialog(
        None,
        panel,
        "Run CPython Script",
        JOptionPane.OK_CANCEL_OPTION,
        JOptionPane.PLAIN_MESSAGE,
    )

    if choice != JOptionPane.OK_OPTION:
        return

    selected_script = SCRIPTS[selector.getSelectedIndex()]
    launch_script(selected_script, argument_field.getText())


class ShowLauncher(Runnable):
    def run(self):
        show_launcher()


# Swing dialogs and components should be created on the event-dispatch thread.
if SwingUtilities.isEventDispatchThread():
    show_launcher()
else:
    SwingUtilities.invokeAndWait(ShowLauncher())
