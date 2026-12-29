# Troubleshooting

## Reader and setup

| Symptom | Action |
| --- | --- |
| Windows blocks Setup | Stop and verify its source. Do not disable protection. |
| Destination rejected | Use a short new local folder. Remove an installed copy of the same version first. |
| Not enough space | Choose another local drive with room for the app and temporary files. |
| No reader window | Keep the whole folder together. Restore a trusted copy and check Windows compatibility. |
| Model unavailable | Open the complete desklib folder as described in chapter 8. Do not rename or add files inside it. |
| Analyze is disabled | Wait for verification, enter text and let the current task finish. |
| Very short text withheld | Supply a longer continuous English paragraph. Check exclusions and headings. |
| Incorrect columns or empty PDF | Compare with the source. Use a corrected UTF-8 text copy, or perform OCR locally first. |
| Analysis stops | Keep your source file, close other applications and retry. Use Clear before switching documents. |
| Report cannot be saved | Choose an accessible local folder and a new filename ending in .pdf. |
| No flagged percentage | This is intentional. Independent validation is incomplete. |

## Developer checks

If the launcher cannot compile, check the .NET Framework x64 compiler and the locked environment. If the setup compiler is missing, run the explicit compiler preparation step. Never substitute an unverified binary.

If a job fails, look at the first failure above the summary. Check available space on both the temporary drive and project drive. Check that the source is in a short path. A directory without BUILD.json is incomplete. Start a new job and preserve successful previous builds.

When reporting an issue, provide the app version, Windows version and a synthetic reproduction. Omit real documents, paths, report excerpts and account identifiers.
