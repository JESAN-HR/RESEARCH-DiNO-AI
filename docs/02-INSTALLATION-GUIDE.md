# Installation guide

This is an unsigned private development build. Use only a package made by someone you trust. If Windows or your organization blocks it, stop and consult your administrator. Keep security protections enabled.

## What you need

| Item | Planning minimum | Recommended |
| --- | --- | --- |
| Windows | Windows 10 x64 with .NET Framework 4.8 | Supported Windows 11 x64 |
| Processor | Modern x64 CPU compatible with the bundled libraries | Four or more cores |
| Memory | 8 GB of system RAM | 16 GB for long papers |
| Free space | 4 GB after saving Setup | 8 GB or more for another version |
| Display | Enough space to scroll the reader | 1080p or larger |

These are planning estimates. The minimum hardware configuration has not been certified. No separate Python, GPU, login or model download is needed with the complete package.

## Install for your Windows account

1. Keep the setup file and SHA256SUMS from the trusted builder together. Ask the builder to confirm the file matches the trusted checksum before use.
2. Double-click RESEARCH-DiNO-A-Setup-0.3.0-x64.exe. Confirm the expected product and version on the welcome screen.
3. Leave the suggested local folder in place or choose a short new folder on a local drive. Existing folders are refused. Spaces are fine.
4. Choose whether to add a desktop shortcut. Check the destination and available space, then choose Install. Wait while Setup copies the local runtime and model.
5. Select Open RESEARCH-DiNO-A! if desired, then Finish. Otherwise find the version in Start. Wait for Verified and try the example in chapter 1.

## Portable alternative

Copy the entire portable folder to a writable local drive. Start RESEARCH-DiNO-A.exe there. Start.cmd is a fallback. Copying the launcher alone leaves out the model and runtime. A GitHub source download requires the developer steps in chapter 4.
