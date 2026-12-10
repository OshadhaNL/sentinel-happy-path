import json
import os
from pathlib import Path

import pytest
from dotenv import load_dotenv

from config.tenant_loader import active
if not active():
    load_dotenv()

from config.settings import BASE_URL, TIMEOUT
from config.execution_defaults import apply_defaults
from pages.clientReusePolicy import REUSE_VERIFIED_TESTS, VERIFIED_WORKFLOW_CAMERA_TESTS

apply_defaults(BASE_URL)

ROOT = Path(__file__).resolve().parent
CORE_MANIFEST = ROOT / "supervisor_demo_manifest.json"
LEGACY_INDIVIDUAL_ONBOARDING = ROOT / "tests/ui/test_individual_onboarding_page.py"
CAMERA_BACKED_FIXTURES = {"docs_gap_ready", "kyc_verification_complete"}


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def default_timeout() -> int:
    return TIMEOUT


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    args = [
        arg
        for arg in browser_type_launch_args.get("args", [])
        if not arg.startswith((
            "--use-fake-device-for-media-stream",
            "--use-fake-ui-for-media-stream",
            "--use-file-for-fake-video-capture",
        ))
    ]

    return {
        **browser_type_launch_args,
        "args": args,
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "permissions": [] if os.getenv("SENTINEL_NO_REAL_CAMERA") == "1" else ["camera"],
    }


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    # Apply these markers before pytest evaluates the user's -m expression.
    manifest = {}
    if CORE_MANIFEST.is_file():
        manifest = json.loads(CORE_MANIFEST.read_text(encoding="utf-8"))
    core_nodeids = set(manifest.get("nodeids", []))
    stabilization_nodeids = set(manifest.get("stabilization_nodeids", []))

    for item in items:
        if item.path == LEGACY_INDIVIDUAL_ONBOARDING:
            camera_setup = (
                item.originalname in REUSE_VERIFIED_TESTS
                or item.originalname in VERIFIED_WORKFLOW_CAMERA_TESTS
                or CAMERA_BACKED_FIXTURES.intersection(item.fixturenames)
            )
            if camera_setup:
                item.add_marker(pytest.mark.camera)

        if item.nodeid in stabilization_nodeids:
            item.add_marker(pytest.mark.under_stabilization)

        if item.nodeid in core_nodeids:
            for marker in ("camera", "under_stabilization"):
                if item.get_closest_marker(marker):
                    raise pytest.UsageError(f"Core demo contains a test marked {marker}: {item.nodeid}")
            item.add_marker(pytest.mark.core_demo)


def pytest_configure(config):
    """Reject unsafe parallel scheduling before any shared-client test starts.

    xdist workers receive a separate config, so check --dist only on the
    controller. With --dist=loadfile, tests from the individual onboarding
    module run sequentially on a single worker while other files run on the
    remaining workers. This does not protect against other modules deliberately
    modifying the same seeded client ID.
    """
    if hasattr(config, "workerinput"):
        return  # xdist worker; controller already validated its scheduler

    seeded_reuse = (
        os.getenv("TEST_REUSE_VERIFIED", "1") != "0"
        and os.getenv("TEST_REUSE_USE_EXISTING", "0") == "1"
        and bool(os.getenv("TEST_REUSE_CLIENT_ID", "").strip())
    )
    if not seeded_reuse:
        return

    workers = config.getoption("numprocesses", default=None)
    distribution = config.getoption("dist", default="load")
    if workers and distribution != "loadfile":
        raise pytest.UsageError(
            "Seeded shared-client reuse with parallel workers requires "
            "--dist=loadfile. Run with -n 6 --dist=loadfile, or use -n 0."
        )
