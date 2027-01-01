import hashlib
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

DEV_DIR = Path(__file__).resolve().parent.parent
IMAGE_DIR = DEV_DIR / "image"
REPO_ROOT = DEV_DIR.parent
ENGINE = os.environ.get("DEVTOOL_ENGINE", "docker")
IDLE = os.environ.get("DEVTOOL_IDLE", "60")
UID = os.getuid() if hasattr(os, "getuid") else 0
GID = os.getgid() if hasattr(os, "getgid") else 0
SIGNALS = [
    signal.Signals[name]
    for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2")
    if name in signal.Signals.__members__
]

# the project's own settings, such as AIM_KROKI_URL, reach the tools in the container too
PASSED_ENV = [arg for name in os.environ if name.startswith("AIM_") for arg in ("--env", name)]

IMAGE_HASH = hashlib.sha256(
    b"".join(f.read_bytes() for f in sorted(IMAGE_DIR.iterdir()))
).hexdigest()[:12]
REPO_HASH = hashlib.sha256(str(REPO_ROOT).encode()).hexdigest()[:8]
IMAGE = f"aim-devtools:{IMAGE_HASH}"
CONTAINER = f"aim-devtools-{REPO_HASH}-{IMAGE_HASH}-{UID}"


def container_path(path: Path) -> str:
    if not path.drive:
        return str(path)
    return "/" + "/".join([path.drive[0].lower(), *path.parts[1:]])


def engine(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([ENGINE, *args], capture_output=True, text=True, check=False)


def succeeds(*args: str) -> bool:
    return engine(*args).returncode == 0


def stop() -> None:
    ids = engine("ps", "--quiet", "--filter", f"name=^aim-devtools-{REPO_HASH}-").stdout.split()
    if ids:
        _ = engine("stop", *ids)


def ensure_image() -> None:
    if not succeeds("image", "inspect", IMAGE):
        print(f"devtool: building {IMAGE}", file=sys.stderr)
        built = engine("build", "--quiet", "--tag", IMAGE, str(IMAGE_DIR))
        if built.returncode:
            sys.exit(built.stderr.rstrip() or built.returncode)


def ensure_container() -> None:
    error = ""
    for _ in range(10):
        if succeeds("exec", CONTAINER, "touch", "/tmp/devtools/last"):
            return
        started = engine(
            "run",
            "--detach",
            "--rm",
            "--init",
            "--name",
            CONTAINER,
            "--user",
            f"{UID}:{GID}",
            "--mount",
            f"type=bind,source={REPO_ROOT},target={container_path(REPO_ROOT)}",
            "--volume",
            "aim-devtools-cache:/cache",
            "--env",
            f"DEVTOOL_IDLE={IDLE}",
            "--env",
            f"UV_PROJECT_ENVIRONMENT=/cache/venvs/{REPO_HASH}",
            IMAGE,
        )
        if started.returncode:
            error = started.stderr
            time.sleep(0.3)
    sys.exit(f"devtool: could not start {CONTAINER}\n{error}".rstrip())


def run(tool: str, args: list[str], cwd: Path) -> int:
    run_id = str(os.getpid())
    tty = ["-t"] if sys.stdin.isatty() and sys.stdout.isatty() else []

    def forward(signum: int, _frame: object) -> None:
        _ = succeeds(
            "exec",
            CONTAINER,
            "bash",
            "-c",
            'kill -s "$1" -- "-$(<"/tmp/devtools/active/$2")"',
            "_",
            signal.Signals(signum).name,
            run_id,
        )

    for sig in SIGNALS:
        _ = signal.signal(sig, signal.SIG_IGN)
    client = subprocess.Popen(
        [
            ENGINE,
            "exec",
            "-i",
            *tty,
            "--workdir",
            container_path(cwd),
            "--env",
            "TERM",
            *PASSED_ENV,
            CONTAINER,
            "devtools-run",
            run_id,
            tool,
            *args,
        ]
    )
    for sig in SIGNALS:
        _ = signal.signal(sig, forward)

    status = client.wait()
    return status if status >= 0 else 128 - status


def run_native(tool: str, args: list[str]) -> int:
    paths = os.environ.get("PATH", "").split(os.pathsep)
    kept = [p for p in paths if p and Path(p).resolve() != DEV_DIR / "bin"]
    os.environ["PATH"] = os.pathsep.join(kept)
    command = [tool, *args] if tool in ("uv", "uvx") else ["uv", "run", "--", tool, *args]
    if os.name != "nt":
        os.execvp(command[0], command)
    try:
        return subprocess.call(command)
    except KeyboardInterrupt:
        return 130


def main() -> int:
    args = sys.argv[1:]
    if args[:1] == ["devtool"]:
        args = args[1:]
    if not args:
        sys.exit("usage: devtool <tool> [args...] | devtool --stop")
    tool, *args = args

    script = REPO_ROOT / "scripts" / f"{tool}.py"
    if script.is_file():
        path = str(script) if ENGINE == "none" else container_path(script)
        tool, args = "python", [path, *args]

    if ENGINE == "none":
        return 0 if tool == "--stop" else run_native(tool, args)

    if tool == "--stop":
        stop()
        return 0

    cwd = Path.cwd()
    if not cwd.is_relative_to(REPO_ROOT):
        sys.exit(f"devtool: run {tool} from inside {REPO_ROOT}")

    ensure_image()
    ensure_container()
    return run(tool, args, cwd)


if __name__ == "__main__":
    sys.exit(main())
