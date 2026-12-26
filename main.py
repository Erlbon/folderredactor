"""The Ⅎolder Redactor -- entry point.

Startup (crash logging, taskbar icon ID, theme, message-box width) is redactor_common.gui.app_bootstrap.run_app(),
shared with the other Redactor apps. The update framework's flags (--check-update, --update) are answered first, with
no window; a first argument that is a command name runs the command line instead (foldercli); anything else, a folder
path for example, starts the window.
"""

import os
import sys

from core import crash_log
from core.app_paths import asset_path
from core.version import APP_NAME, APP_REPO_URL, APP_VERSION
from foldercli import COMMANDS, cli_requested
from redactor_common.gui.app_bootstrap import run_app


def update_command(args) -> bool:
    """Whether the family's update command line (redactor_common.core.update_cli) answers these arguments: --check-update
    and --update, and --version when it is asked for a --result-file (the release gate reads the bare build number from
    there; the windowed exe has no console). A plain `folderredactor --version` stays the command line's, and so does
    every argument after a command name: `notes PATH --update` is the notes command's own flag (refresh old notes)."""
    if args and args[0] in COMMANDS:
        return False
    return "--check-update" in args or "--update" in args or ("--version" in args and "--result-file" in args)


def main() -> int:
    if update_command(sys.argv[1:]):
        # The update framework (redactor_common docs/update-framework.md): what this copy would do with a release, or do it.
        from redactor_common.core import update_cli

        return update_cli.handle(sys.argv[1:], APP_NAME, APP_VERSION, APP_REPO_URL)
    if cli_requested(sys.argv):
        # One exe: `folderredactor notes ...` is the command line (no window). See foldercli/main.py.
        from redactor_common.cli import run
        from foldercli.main import main as cli_main

        return run(cli_main, sys.argv[1:])

    from gui.main_window import STILL_RUNNING, folder_from_argv, start_window

    initial_folder = folder_from_argv(sys.argv)  # `folderredactor.exe D:/Music` opens that library
    code = run_app(
        app_name=APP_NAME,
        window_factory=lambda: start_window(initial_folder),
        crash_log_path=crash_log.log_path(),
        app_user_model_id="Erlbon.FolderRedactor.GUI.1",
        icon_path=asset_path("assets/icon.ico"),
    )
    if STILL_RUNNING:  # a lookup thread waiting for an answer: it writes no notes, and Python cannot end it
        os._exit(code)
    return code


if __name__ == "__main__":
    sys.exit(main())
