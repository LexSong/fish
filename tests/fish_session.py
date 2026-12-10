"""One login fish that stays open and runs the scripts of every test.

Starting a login fish takes ~0.33s, and a script in an open one takes ~5ms.
"""

import os
import re
import subprocess
from pathlib import Path

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
DONE = re.compile(r"<<fish-session-done (\d+)>>")


def convert_to_msys2_path(path: Path) -> str:
    return "/" + path.as_posix().replace(":", "", 1)


def quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"


class FishSession:
    def __init__(self) -> None:
        # fish checks each variable's value for a folder, and on this Claude Code
        # named pipe that check takes 30s. The variable exists only under Claude
        # Code.
        env = dict(os.environ)
        env.pop("CLAUDE_CODE_MESSAGING_SOCKET", None)
        # The msys2 shim is a cmd script, and cmd breaks fish code that holds
        # `;` or `:`. So the only code on the command line is a path.
        loop = convert_to_msys2_path(TESTS / "fish_session.fish")
        self._process = subprocess.Popen(
            f'msys2 -no-start -defterm -shell fish -here -c "source {loop}"',
            cwd=REPO,
            env=env,
            shell=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )

    def run(self, script: str) -> list[str]:
        """Run the script in the repo folder, and return the lines it prints.

        Variables set with `set -l` do not reach the next script.
        """
        assert self._process.stdin is not None
        assert self._process.stdout is not None
        assert "\0" not in script
        self._process.stdin.write(script.encode() + b"\0")
        self._process.stdin.flush()
        lines = []
        for raw in self._process.stdout:
            line = raw.decode().removesuffix("\n")
            done = DONE.fullmatch(line)
            if done is None:
                lines.append(line)
                continue
            status = int(done[1])
            if status != 0:
                raise RuntimeError(f"fish script ended with status {status}:\n{script}")
            return lines
        raise RuntimeError(f"fish exited during the script:\n{script}")

    def close(self) -> None:
        assert self._process.stdin is not None
        self._process.stdin.close()
        self._process.wait()
