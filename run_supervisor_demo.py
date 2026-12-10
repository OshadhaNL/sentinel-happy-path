"""Run the curated Sentinel AUSTRAC QA supervisor suite."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv
import pytest


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "supervisor_demo_manifest.json"
QA_HOST = "sentinel-austrac-qa.northlark.com"


class SupervisorReport:
    def __init__(self, title):
        self.title = title
        self.deselected = 0

    @pytest.hookimpl(optionalhook=True)
    def pytest_html_report_title(self, report):
        report.title = self.title

    @pytest.hookimpl(tryfirst=True)
    def pytest_sessionstart(self, session):
        from pytest_metadata.plugin import metadata_key

        metadata = session.config.stash[metadata_key]
        for key in list(metadata):
            if key not in {"Python", "Platform", "Packages", "Plugins"}:
                del metadata[key]

    @pytest.hookimpl(optionalhook=True)
    def pytest_html_results_summary(self, prefix, summary, postfix):
        prefix.append(f"<p>Sentinel AUSTRAC QA · Chromium · Deselected: {self.deselected}</p>")
        postfix.append("<p>Captured output, QA data values and browser artifacts are omitted.</p>")

    def pytest_deselected(self, items):
        self.deselected += len(items)

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_logreport(self, report):
        # Assertions and Playwright call logs can contain credentials or client data.
        report.sections.clear()
        report.extras = []
        if report.skipped and isinstance(report.longrepr, tuple):
            path, line, _ = report.longrepr
            report.longrepr = (Path(path).name, line, "Skipped: test prerequisite unavailable")
        elif report.longrepr:
            location = getattr(report.longrepr, "reprcrash", None)
            if location:
                source = Path(location.path).name
                report.longrepr = f"{report.when.capitalize()} {report.outcome} at {source}:{location.lineno}"
            else:
                report.longrepr = f"{report.when.capitalize()} {report.outcome}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    browser = parser.add_mutually_exclusive_group()
    browser.add_argument("--headed", action="store_true")
    browser.add_argument("--headless", action="store_true")
    parser.add_argument("-n", "--workers", default=0, type=int)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--camera-only", action="store_true")
    selection.add_argument("--individual-expanded", action="store_true")
    parser.add_argument("--collect-only", "--preview", action="store_true")
    parser.add_argument("--html", type=Path, help="Override the default HTML report path")
    args = parser.parse_args(argv)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if args.workers < 0:
        parser.error("--workers must be zero or greater")
    if args.workers > 1 and (args.camera_only or not manifest["parallel_safe"]):
        parser.error("This selection requires serial execution. Use --workers 0 or 1.")

    os.chdir(ROOT)
    load_dotenv(ROOT / ".env")
    from config.settings import BASE_URL

    target = urlsplit(BASE_URL)
    if not args.collect_only and (target.scheme, target.netloc) != ("https", QA_HOST):
        parser.error("Live execution requires the Sentinel AUSTRAC QA origin")

    if args.camera_only and not args.collect_only:
        if args.headless:
            parser.error("Real camera validation requires headed execution")
        if os.getenv("HAPPY_PATH_ALLOW_CAMERA") != "1" or os.getenv("SCREENING_ALLOW_ANALYZE") != "1":
            parser.error("Approved QA identity and screening opt-in required: HAPPY_PATH_ALLOW_CAMERA=1 and SCREENING_ALLOW_ANALYZE=1")
        if os.getenv("TEST_REUSE_USE_EXISTING", "0") == "1":
            parser.error("Camera expansion requires fresh QA clients; set TEST_REUSE_USE_EXISTING=0")

    key = "camera_nodeids" if args.camera_only else "individual_expanded_nodeids" if args.individual_expanded else "nodeids"
    selectors = manifest[key]
    if not selectors or len(selectors) != len(set(selectors)):
        parser.error(f"{key} must contain a nonempty, unique set of pytest node IDs")
    marker = "camera and not under_stabilization" if args.camera_only else "not camera and not under_stabilization" if args.individual_expanded else "core_demo and not camera"
    heading = "Real Camera Validation" if args.camera_only else "Individual Onboarding Expansion" if args.individual_expanded else "Core Functional Validation"
    report_plugin = SupervisorReport(f"Sentinel | {heading}")
    xdist_workers = args.workers if args.workers > 1 else 0
    options = [
        *selectors, "-m", marker, "-n", str(xdist_workers), "--dist=loadfile",
        "--browser=chromium", "--tracing=off", "--video=off", "--screenshot=off",
        "--tb=no", "-rN",
    ]
    if args.headed or (args.camera_only and not args.headless):
        options.append("--headed")
    if args.collect_only:
        options.extend(["--collect-only", "-q"])
    else:
        filename = "supervisor_camera_report.html" if args.camera_only else "individual_expanded_report.html" if args.individual_expanded else "supervisor_demo_report.html"
        report_path = (args.html or ROOT / "reports" / filename).resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        options.extend(["-v", f"--html={report_path}", "--self-contained-html"])
    return int(pytest.main(options, plugins=[report_plugin]))


if __name__ == "__main__":
    raise SystemExit(main())
