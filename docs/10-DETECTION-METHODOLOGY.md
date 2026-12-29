# Understand a result

## What the model sees

Desklib Academic v1.01 runs on the CPU in full precision. It converts selected English writing into tokens and gives each bounded passage a response to the model's AI-generated class. The reader reserves two of 512 token positions for special tokens. Long text is divided into windows. A token is not necessarily a word.

An isolated passage needs at least 20 words of local evidence. Short targets may borrow selected context from the same section. Exclusions break context. A borrowed word is counted only in its own target. The report shows when context was used. A missing score is not a low score.

## Four different questions

| Concept | Meaning in this edition |
| --- | --- |
| Raw response | Strength of a classifier response to a particular passage |
| Decision | Would require a validated operating threshold |
| Flagged share | Would count unique flagged words among eligible words |
| Authorship | Cannot be established by the reader |

A high raw response can occur on careful human writing. A low response can occur on an AI draft made from real notes. Do not average raw values or multiply one by 100 to estimate authorship.

## Read the coverage

The preview count includes headings and other material that might be excluded. Findings show analyzed and excluded words, source locations and reasons. Amber marks analyzed prose. Gray marks exclusions. Check the full preview before interpreting a result. The automatic table rules look for column structure, alignment rows or grouped tabs. Inline mathematics can still need manual review.

Production percentages for flagged, uncertain and unflagged writing remain unavailable. Use an author's drafts, sources and process to understand how the work was produced.
