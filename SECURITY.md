# Mobile test safety

Appium binds only to loopback and does not enable relaxed security. Use a dedicated test device or emulator. Set APPIUM_DEVICE_NAME as needed; avoid publishing hardware serial numbers. The fixture waits for readiness and closes the driver and server on failure. Pull requests perform source checks only; Android execution requires a configured device and UiAutomator2.

The legacy requirements file needs modernization and compatibility testing. The UI scenarios need explicit outcome assertions before claiming functional coverage. Existing tracked bytecode and Git history need separate review.
