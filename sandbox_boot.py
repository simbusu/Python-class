"""Starts a student's program. Used by runner.py - not run directly.

In "grade" mode, input("prompt") does not print the prompt, so a student's
program that asks "Enter a number:" is still marked correct.
Tracebacks are shortened so they point at the student's own code."""
import builtins
import sys
import traceback

path, mode = sys.argv[1], sys.argv[2]
with open(path, encoding="utf-8") as f:
    source = f.read()

if mode == "grade":
    def _quiet_input(prompt=""):
        line = sys.stdin.readline()
        if not line:
            raise EOFError("EOF when reading a line (your program asked for more input than was given)")
        return line[:-1] if line.endswith("\n") else line
    builtins.input = _quiet_input

sys.argv = ["main.py"]
namespace = {"__name__": "__main__", "__builtins__": builtins}

try:
    compiled = compile(source, "main.py", "exec")
except SyntaxError:
    traceback.print_exc(limit=0)
    sys.exit(1)

try:
    exec(compiled, namespace)
except SystemExit:
    raise
except BaseException as e:
    tb = e.__traceback__.tb_next if e.__traceback__ else None
    sys.stdout.flush()
    traceback.print_exception(type(e), e, tb)
    sys.exit(1)
