# Release checklist

This checklist is for a release maintainer. Build completion and public release approval are separate decisions.

## Source and evidence

1. Record the commit, version, dependency set, toolchain, build ID, payload manifest and installer hash. Verify model digests and CPU parity. Review test failures, skips and numerical drift.
2. Recheck repeat selection, cancellation, omitted context, mathematical prose, malformed inputs and both PDF modes. Confirm no percentage can appear on uncalibrated or incomplete results.
3. Check that documentation and screenshots match the release candidate. Confirm that all example materials are synthetic and all research reports contain aggregates only.

## Disposable Windows test

4. Start with a clean x64 VM snapshot, standard account, no Python, developer packages, model cache or GPU. Disconnect its virtual network. Transfer the trusted setup. Confirm version, checksum and disk needs.
5. Test insufficient space and a deliberately damaged copy in a disposable snapshot. Expect safe refusal. Restore the snapshot and test a new path with spaces, progress, optional shortcuts and launch.
6. Open sample TXT, DOCX and selectable PDF. Repeat, cancel, retry, export, clear, reopen and test a long document. Check 100%, 125%, 150% and 175% display scales. Record Python and native network observations separately.
7. Test alternate builds, rollback, uninstall and reinstall. Leave synthetic reports in a separate folder and confirm their contents are preserved. Restore the test snapshot.

## Before any external distribution

8. Audit every runtime, DLL, font, model, tokenization asset and notice. Confirm upstream licenses and any source or relinking requirements. Review the installer tool terms.
9. Sign the launcher and uninstaller through the configured build toolchain, then sign and timestamp Setup. Recompute hashes after signing and retest signed artifacts. Keep keys outside the repository.
10. Require written distribution authorization and an independent scientific review. Hold release while a gate remains open.
