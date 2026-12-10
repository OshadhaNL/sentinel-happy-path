Expanded critical suite
Extract at project root. Existing test scripts unchanged.
python run_critical_release.py --collect-only
python run_critical_release.py --headed
python run_critical_release.py --headed --no-camera
Camera-free selection conservatively excludes legacy individual onboarding file and camera-related node/fixture names; not a guarantee against indirect camera use. Excluded scenarios do not clear release gate. Existing gap rows remain partial/not verified. Collection determines actual execution count; static selector validation is not live execution. Existing test fixtures and write permissions still apply. Run only in QA with test payment credentials and no concurrent settings writers. Reports in reports/critical.
