# HEC-DSSVue Jython 2.7 entry point for one external CPython script.
#
# This launcher does not use RTS classes or rts_cpython_bridge.py. Assign it to
# a DSSVue script button after choosing the CPython script directory below.

import os
import subprocess


PYTHON_HOME_ENV = "PYTHON_CWMS_HOME"

# Choose the directory containing the CPython script.
SCRIPT_DIRECTORY = r"C:\path\to\python\scripts"

# A DSSVue launcher can target a script stored with an RTS watershed even
# though RTS is not running:
#
# SCRIPT_DIRECTORY = os.path.join(
#     r"C:\watersheds\example",
#     "scripts",
#     "python",
# )
#
# To keep the CPython script beside this Jython launcher instead:
#
# SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

DOWNLOAD_DIRECTORY = os.path.join(os.environ["USERPROFILE"], "Downloads")
SCRIPT_PATH = os.path.join(
    SCRIPT_DIRECTORY,
    "daily_reg_sheet_python.py",
)

# Use a list so spaces in paths remain part of the same argument.
SCRIPT_ARGUMENTS = [
    "report",
    "--output-dir",
    DOWNLOAD_DIRECTORY,
    "--no-log-file",
    "--open",
]


python_home = os.environ.get(PYTHON_HOME_ENV)
if not python_home:
    raise RuntimeError(
        "%s environment variable is not set" % PYTHON_HOME_ENV
    )

python_executable = os.path.join(python_home, "python.exe")
if not os.path.isfile(python_executable):
    raise RuntimeError(
        "Python executable not found: %s" % python_executable
    )

if not os.path.isfile(SCRIPT_PATH):
    raise RuntimeError("Python script not found: %s" % SCRIPT_PATH)

child_env = os.environ.copy()
child_env["PYTHONUNBUFFERED"] = "1"
child_env["PATH"] = (
    python_home
    + os.pathsep
    + child_env.get("PATH", "")
)

command = [python_executable, "-u", SCRIPT_PATH]
command.extend(SCRIPT_ARGUMENTS)

print("Starting command:")
print(subprocess.list2cmdline(command))

# Standard output and error remain attached to the DSSVue script console.
return_code = subprocess.call(
    command,
    cwd=os.path.dirname(SCRIPT_PATH),
    env=child_env,
)
if return_code:
    raise RuntimeError(
        "Python script exited with return code %s" % return_code
    )
