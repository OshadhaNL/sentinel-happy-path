# Onboarding non-camera execution

Extract at project root, overwriting only included files. No test files or test functions are removed. Existing paths and supervisor manifests are preserved.

Run `python run_onboarding_non_camera.py --collect-only` then `python run_onboarding_non_camera.py`. Use `--section main`, `pending`, `individual`, or `entity` to isolate failures. Optional `--verified-client SENTINEL...` enables existing reuse-policy tests on an explicitly approved verified pending individual. The seed must have matching document and initial form state; some tests may fail if not. Do not use a real client. No automatic verification fallback. Existing policy includes temporary UI edits; verify no autosave before using a shared seed.

The runner defers legacy internal consent tests, real camera dependencies and seed-dependent tests without an approved seed. Original consent tests are retained for later correction. Persistent individual changes requiring fresh verified clients remain deferred. Entity writes remain subject to existing opt-in and disposable record settings. Review those settings before running. The runner is serial and QA-only. Camera permission is not granted and the known live-camera acceptance helper is blocked; this is not a browser-wide guarantee against every possible direct camera call.

Static syntax and test-name preservation checked; live pytest execution and full dependency verification remain pending. No major folder migration yet to avoid breaking imports, fixture paths and manifests.
