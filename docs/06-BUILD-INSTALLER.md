# Build the offline installer

## Generate a private package

From a prepared checkout, double-click BUILD-WINDOWS.cmd or run one of these equivalent full builds in PowerShell.

`.\scripts\build-all.ps1`

`.\scripts\build-installer.ps1`

Allow at least 9 GiB free on the project drive and 4 GiB for temporary extraction. Provide more space for repeated builds. Keep the model and build tools on disk. The build runs tests, CPU parity, the launcher, guides, portable checks, Inno compilation, temporary extraction and checksums. It never selects Install.

## Locate and verify

1. Read the new folder printed after Verified private build. Each build gets a unique suffix under `dist\v0.3.0`. Check BUILD.json for success and the payload size.
2. In that folder open offline. It contains the setup executable and SHA256SUMS. In PowerShell in this offline folder, run the following command.

`Get-FileHash .\RESEARCH-DiNO-A-Setup-0.3.0-x64.exe -Algorithm SHA256`

3. Compare all hexadecimal digits with the trusted build summary. A checksum detects changes. A checksum obtained from the same untrusted sender cannot authenticate the publisher.
4. Keep installer testing in an isolated Windows account or disposable VM. Follow chapter 15 before distribution.

## Packaging decision

Inno Setup 6.7.4 supports the large single-file payload, compression, per-user shortcuts and an uninstaller. The app already has a self-contained folder. A WiX MSI would add component and upgrade authoring for thousands of files. Reconsider MSI for centrally managed installations.

The installer checks for an existing version, folder conflicts, path length and disk capacity. Its verification-only startup extracts to temporary storage and exits. That test does not exercise registration, rollback or uninstallation. The toolchain includes Inno Setup by Jordan Russell and Martijn Laan.
