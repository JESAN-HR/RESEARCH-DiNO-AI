# RESEARCH-DiNO-A! model registry

## Desktop baseline

[Desklib Academic v1.01](https://huggingface.co/desklib/ai-text-detector-academic-v1.01/tree/fe9b4da50ee2cca5c877d607640681609170e363) · revision `fe9b4da50ee2cca5c877d607640681609170e363` · English · CPU-only PyTorch FP32. The [pinned card](https://huggingface.co/desklib/ai-text-detector-academic-v1.01/blob/fe9b4da50ee2cca5c877d607640681609170e363/README.md) and [Microsoft base card](https://huggingface.co/microsoft/deberta-v3-large) list MIT. No separate license file accompanies this checkpoint. The base model revision is unspecified. Exact attribution, tokenizer lineage and notice obligations remain to be reviewed. Approved here only for a local development test. No public binary clearance.

The [application manifest](../src/research_dino_a/registry.json) is authoritative. The local folder must contain exactly these eight files. The upstream Git control file is deliberately omitted. Each scan verifies the complete pack, rejects extra or missing files and loads the network strictly from safetensors. No remote Python or pickle is accepted.

| File | SHA-256 |
| --- | --- |
| README.md | `fc96c73cca0227fde06d3e97df9f766c2ed5cb988acda3b3cd2b86cf08a8ebf0` |
| config.json | `a9512ad54a256ca2e26bb16336cfcaa7c93d071a8667c659044003ef3973a9e2` |
| model.safetensors | `8873c1810aefb8653a1e9dc802d8b8c44da8406f615b7c8280efe561ab6867e8` |
| tokenizer.json | `5124ef2ead1a10a717703bc436de7f353da76d6340e4587719b42b1693707964` |
| tokenizer_config.json | `e6c4c771911c211618a2d46488dc7e9e499f051773cd4ff4faeca6fe55fdf569` |
| special_tokens_map.json | `9463f61e1b109a8eb4688b829260d7c6b1e6dff04c98ff7269bb89e2b92369b9` |
| added_tokens.json | `dc046d04c9b0ada7ae6f1dc89c465801799acdf0c9a6aab8c15a1b2d5ca4e91f` |
| spm.model | `c679fbf93643d19aab7ee10c0b99e460bdbc02fedf34b92b05af343b4af586fd` |

The encoder is DeBERTa v3 large through the DebertaV2 implementation. Mean-pool the final hidden states over the attention mask, including the special tokens, then apply the learned 1×1024 classifier plus scalar bias and sigmoid. Positive class 1 means AI-generated in the card, class 0 is the opposite model label. No decision threshold or calibration is installed. The v0.2.0 pilot cutoffs are stored outside the app and cannot be imported by the reader. The research command checks the revision, files, backend, package versions, language, CPU settings, protocol and preprocessing digests. No validated length range exists. Baseline weights and label order are unchanged. Padding is on the right with ID 0, CLS is 1 and SEP is 2. The fast tokenizer uses the supplied SentencePiece assets. Its maximum length is effectively unspecified. The example pads to 768 with relative attention. The app conservatively uses the configuration's 512 positions including two special tokens, hence 510 content tokens. The 768-token reference and dynamically padded adapter agreed on one short sample. This does not validate every possible input length.

## Research candidates

The separate [comparison registry](../tools/candidates.json) includes exact SHA-256 values for each downloaded graph, tokenizer and card. None are part of the desktop distribution. Whole source passages remain intact. No normalized offsets are reused for highlights.

- [LLM-DetectAIve project](https://github.com/mbzuai-nlp/LLM-DetectAIve/tree/e92c588594c48c980d568244e67b99636f70bb58) links the [Space inference code](https://huggingface.co/spaces/raj-tomar001/LLM-DetectAIve/blob/75c5a84d0815092a455cf9b2b105c0fb4d6277d3/app.py) at `75c5a84d0815092a455cf9b2b105c0fb4d6277d3`. Its [DeBERTa config](https://huggingface.co/spaces/raj-tomar001/LLM-DetectAIve/blob/75c5a84d0815092a455cf9b2b105c0fb4d6277d3/deberta-base/config.json) uses generic labels. The actual app maps 0 to human, 1 to human polished by AI, 2 to generated and 3 to AI-written then machine-humanized. A future broad assistance comparison can use 1 − P(0). Generation needs separate validation. No clear weight license in Space metadata. No checkpoint downloaded or scored.
- [Tamarillo Tiny EN](https://huggingface.co/Tamarillo/ai-text-forensics-guard-tiny-en/tree/a89177a27ccd81b17a49af0f3fd8a5ffcf8388e6) at `a89177a27ccd81b17a49af0f3fd8a5ffcf8388e6` lists Apache-2.0. Raw ONNX, 2,048-token limit, tokenizer.json and unscaled class-1 softmax. The optional upstream temperature is separate from this research output. Training includes RAID and MAGE data.
- [GPTTrace Ettin 150M v5e by nakas](https://huggingface.co/nakas/gpttrace-ettin150-text-v5e/tree/9dadc95474b74a7be285866203788a6568b3c216) at `9dadc95474b74a7be285866203788a6568b3c216` lists [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The normalization mapping in tools/compare.py follows [the credited upstream normalization](https://huggingface.co/nakas/gpttrace-ettin150-text-v5e/blob/9dadc95474b74a7be285866203788a6568b3c216/normalize.py), reorganized into a character translation table and word substitution. Retain that license and attribution for the mapping. The comparison removes invisible formatting and handles lookalikes before tokenization. Released INT8 graph, 512 tokens, class-1 softmax. Skip pairs too long for any detector to avoid comparing different excerpts. No FP32 or quantization parity claim.

## v0.3.0 review

Retain FP32 and no ensemble. Compare Tiny and Ettin on the [crossed design](CROSSED-PLAN.md), with CPUExecutionProvider only. Their model cards list [Apache-2.0](https://huggingface.co/Tamarillo/ai-text-forensics-guard-tiny-en) and [CC BY-SA 4.0](https://huggingface.co/nakas/gpttrace-ettin150-text-v5e) respectively. These are distinct models with different training and tokenization. Their results cannot isolate the effect of ONNX or INT8.

[OpenAI's RoBERTa base detector](https://huggingface.co/openai-community/roberta-base-openai-detector) has MIT metadata and targets GPT-2 outputs. That training domain makes it a historical comparator with no demonstrated transfer to current notes drafting. [LLM-DetectAIve](https://github.com/mbzuai-nlp/LLM-DetectAIve) has useful categories but its weight terms remain unresolved. Neither was scored here. [ONNX Runtime quantization guidance](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) informs a later same-model trial. Compare FP32 and quantized variants on unused development material, check drift by length and recalibrate before a held-out comparison. Style features and an ensemble would require separate labeled development material, multilingual fairness checks and independent replication. No deployment change is justified.

## Local distribution gate

For an external release, verify the exact asset licenses and authors, include all required notices and corresponding library access or relinking materials, and check the Windows runtime, PySide6/Qt, ReportLab fonts, ML stack and native dependencies. The locally assembled folder retains installed metadata and Python's license. It is unsigned and has not passed that review. The project's source license does not replace third-party terms.
