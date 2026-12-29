# RESEARCH-DiNO-A! v0.3.0 dependency review

**Private builds only.** This inventory records engineering checks. It grants no public redistribution approval. Preserve the project's MIT notice and keep upstream rights separate.

## Runtime and package inventory

The build carries CPython 3.12.16 with its license, runtime packages with installed metadata and THIRD-PARTY.txt. The latter lists the 32 selected distributions and versions. The audit looked at installed wheel metadata and filenames that include license, licence, copying or notice. A file with such a name does not establish compliance. A redistributable version needs an actual contents review of each wheel, native library and transitive component.

| Component | Evidence and remaining action |
| --- | --- |
| CPython and bundled libraries | Read runtime/LICENSE.txt and the [Python license](https://docs.python.org/3/license.html). Review included DLLs and third-party code, including OpenSSL, compression libraries and SQLite. |
| PySide6 Essentials, Shiboken and Qt 6.10.2 | Installed metadata lists LGPL-3.0-only, GPL-2.0-only or GPL-3.0-only alternatives. Inspect every plugin and module under [Qt for Python licensing](https://doc.qt.io/qtforpython-6/licenses.html). Select a permitted route, include corresponding notices, source access and any required relinking provisions. |
| Visual C++ runtime | Python and PySide supply app-local DLLs. [Microsoft's redistribution terms](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170) require checking the specific files and the distributor's entitlement. Resolve this before publishing. |
| Desklib model, DeBERTa base and tokenizer assets | [MODELS.md](MODELS.md) records pinned digests, MIT metadata, incomplete weight notices and unspecified base revision. Resolve authors, training-derived assets and exact attribution. The pack is only for private testing. |
| SentencePiece 0.2.1 and tokenizers 0.22.2 | The installed metadata file lists lacked obvious standalone license or notice files. Check the [SentencePiece release license](https://github.com/google/sentencepiece/blob/v0.2.1/LICENSE) and [tokenizers release license](https://github.com/huggingface/tokenizers/blob/v0.22.2/LICENSE), both Apache licenses. Supply the applicable texts and upstream notices with any approved redistribution. |
| PyTorch CPU, NumPy, Transformers and dependencies | Preserve all bundled terms, including native math libraries, complex NumPy licensing and Apache notices. Review modified files and notice requirements. Research-only ONNX graphs are excluded. |
| ReportLab, Vera fonts and Pillow | Inspect the included font license and embedding rights for guides and reports. Confirm image library notices and permitted reproduction of screenshots. |
| Other Python dependencies | Check the full inventory including certifi and tqdm with MPL terms. Record exact SPDX terms, attribution, source availability, changes and notice location in a release bill of materials. |
| Inno Setup 6.7.4 | The official compiler installer was signature-checked against Pyrsys B.V. before portable preparation. Retain Jordan Russell and Martijn Laan credits, copyright notices and websites as applicable. See [Inno Setup](https://jrsoftware.org/inno-setup/downloads) and the compiler's license.txt. The compiler is not shipped with the reader. |

## Installation and signing gates

- The local wizard and launcher display a project publisher string. The development files have no signing certificate. Do not claim verified publisher identity.
- Use a protected signing service or hardware-held key and a trusted timestamp. Sign the launcher before staging. Configure signed uninstaller generation in Inno, sign Setup, regenerate checksums and validate the signed installer in a new disposable environment.
- Require explicit approval before publication. The separate review bundle is for technical review. Do not redistribute benchmark inputs or model binaries as part of it.
