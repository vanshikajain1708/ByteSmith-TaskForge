from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT / "workspace"          # cloned target repo lives here
TASKS_DIR = ROOT / "tasks"              # generated Harbor task packages

REPO_URL = "https://github.com/pallets/click.git"
BASELINE_TAG = "8.1.8"                  # pinned release; its commit SHA is resolved and recorded
SRC_GLOB = "src/click/*.py"
SKIP_FILES = {"__init__.py", "_compat.py", "_winconsole.py", "_textwrap.py"}

# Harbor task.toml schema marker. Verify against the official Harbor v0.25.x docs/report.
HARBOR_SCHEMA_VERSION = "1.0"
DOCKER_BASE_IMAGE = "python:3.11-slim"

MAX_FAILING_TESTS = 15                  # a mutation breaking more than this is too noisy
PYTEST_FLAGS = ["-q", "-p", "no:cacheprovider", "-W", "ignore"]
