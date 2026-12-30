# One scan, two reports

[Showcase](../README.md) · [Privacy and security](../../docs/12-PRIVACY-AND-SECURITY.md)

This synthetic export test uses a different draft from the [desktop screenshots](../screenshots/README.md). Both PDFs below record **112 analyzed words and 17 excluded words**. Select a page to open the original PDF.

| [Full report](../../docs/examples/full.pdf) | [Summary only](../../docs/examples/summary.pdf) |
| :---: | :---: |
| [![Full PDF showing analyzed excerpts and withheld exclusions](full.png)](../../docs/examples/full.pdf) | [![Summary PDF with two numbered sections and no excerpts](summary.png)](../../docs/examples/summary.pdf) |

## Where did the 17 words go?

| Excluded content | Words | Reason |
| --- | ---: | --- |
| A separate paragraph | 15 | The reviewer unchecked it. |
| A section heading | 1 | The reader recognized it as a heading. |
| An isolated word | 1 | There was too little nearby prose to score it. |

The full report shows an excerpt from the analyzed passage. The excluded rows show only the reasons. The summary keeps the counts and replaces the original section names with numbers. Neither export assigns an AI-written percentage.

For an unpublished manuscript, review the saved PDF before sharing it. Keep drafts and reports outside synchronized folders unless you have approved that storage.

[How the repeat-scan test works](../../tools/repeat_portable.py) · [Earlier v0.2.0 reports](../../output/v0.2.0/README.md)
