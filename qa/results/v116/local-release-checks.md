# Local release checks (Windows host) · v0.116
- SHA-256: aa3de4ab8c5896229115490a79d6129bb019320d824bbe932ab0a4cec5cb4214
- apksigner: Verifies (v2+v3), CN=MobileSlicer Local Release
- badging: versionCode=116 versionName=0.116
- zip: OK
- JVM partial: UpdateFallback, UiLanguage, CameraFailure, PrinterDiscovery PASS; SafetyRegression+PrintControl PASS after json-test.jar before android.jar
- FLAG_SECURE: not set by app source; PHYS-002 remains device/OS Fold inner display limitation
- Permanent Drive: still v0.111 — not replaced
