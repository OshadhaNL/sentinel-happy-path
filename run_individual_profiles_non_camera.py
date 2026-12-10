"""Serial baseline for existing Individual Profiles; no explicit write scenarios."""
import argparse
import os
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "tests/ui/profiles/individual"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect-only", action="store_true")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    os.chdir(ROOT)
    for key in ("HAPPY_PATH_ALLOW_CAMERA", "HAPPY_PATH_ALLOW_WRITES",
                "TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES", "ACTIVITIES_ALLOW_WRITES",
                "ACTIVITIES_AUTO_SEED", "RISK_TEST_ALLOW_CHANGES",
                "SCREENING_ALLOW_ANALYZE", "SCREENING_ALLOW_WRITES"):
        os.environ[key] = "0"
    os.environ["SENTINEL_NO_REAL_CAMERA"] = "1"
    from dotenv import load_dotenv
    load_dotenv()
    from config.settings import BASE_URL
    url = urlsplit(BASE_URL)
    if (url.scheme, url.netloc) != ("https", "sentinel-austrac-qa.northlark.com"):
        parser.error("This runner is restricted to the Sentinel QA environment.")
    import pytest

    class Selection:
        @pytest.hookimpl(trylast=True)
        def pytest_collection_modifyitems(self, config, items):
            selected, deferred = [], []
            reasons = Counter()
            for item in items:
                name = item.originalname or item.name.split("[")[0]
                reason = None
                if item.get_closest_marker("camera"):
                    reason = "camera"
                elif set(item.fixturenames) & {"writable_profile", "kyc_write", "risk_write", "screening_write"}:
                    reason = "write-client fixture"
                elif item.path.name == "test_individual_activities_page.py":
                    fresh = getattr(item.module, "_FRESH_TESTS", None)
                    if not isinstance(fresh, set):
                        raise pytest.UsageError("Activities fixture routing changed; review runner.")
                    if name in fresh:
                        reason = "fresh disposable Activities client required"
                    elif name == "test_positive_create_transaction_end_to_end":
                        reason = "persistent transaction creation"
                if reason:
                    deferred.append(item)
                    reasons[reason] += 1
                else:
                    selected.append(item)
            items[:] = selected
            if deferred:
                config.hook.pytest_deselected(items=deferred)
            print(f"\\nIndividual Profiles: {len(selected)} selected, {len(deferred)} deferred")
            for reason, count in sorted(reasons.items()):
                print(f"  {reason}: {count}")

    argv = [str(TARGET), "-n", "0", "-v", "-s", "--tb=short", "-rs",
            "--tracing=retain-on-failure"]
    if args.headed:
        argv.append("--headed")
    if args.collect_only:
        argv.extend(["--collect-only", "-q"])
    else:
        (ROOT / "reports").mkdir(exist_ok=True)
        argv.extend(["--html=reports/individual_profiles_non_camera.html", "--self-contained-html"])
    return pytest.main(argv, plugins=[Selection()])

if __name__ == "__main__":
    raise SystemExit(main())
