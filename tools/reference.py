"""Independent CPU check of the pinned Desklib model card's forward path.
The reference is transcribed locally. No downloaded Python is executed.
"""
from research_dino_a.model import DEFAULT, SPEC, Desklib, validate


def compare(text):
    import gc
    import torch
    from transformers import AutoConfig, AutoModel, AutoTokenizer, PreTrainedModel

    # Same architecture, pooling, loading and prediction as the MIT Desklib
    # academic card. Training-only labels and unused threshold are omitted.
    class DesklibAIDetectionModel(PreTrainedModel):
        config_class = AutoConfig

        def __init__(self, config):
            super().__init__(config)
            self.model = AutoModel.from_config(config, trust_remote_code=False)
            self.classifier = torch.nn.Linear(config.hidden_size, 1)
            self.init_weights()

        def forward(self, input_ids, attention_mask=None):
            hidden = self.model(input_ids, attention_mask=attention_mask)[0]
            expanded = attention_mask.unsqueeze(-1).expand(hidden.size()).float()
            summed = torch.sum(hidden * expanded, dim=1)
            pooled = summed / torch.clamp(expanded.sum(dim=1), min=1e-9)
            return {"logits": self.classifier(pooled)}

    folder = validate(DEFAULT)
    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
    model, info = DesklibAIDetectionModel.from_pretrained(
        folder, local_files_only=True, use_safetensors=True, output_loading_info=True)
    assert not any(info.get(k) for k in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs"))
    model.to("cpu").eval()
    assert len(tokenizer.encode(text)) <= SPEC["max_tokens"]
    encoded = tokenizer(text, padding="max_length", truncation=True,
                        max_length=SPEC["reference_padding"], return_tensors="pt")
    with torch.no_grad():
        reference = torch.sigmoid(model(encoded.input_ids, encoded.attention_mask)["logits"]).item()
    del model
    gc.collect()
    adapter = Desklib()
    ids = adapter.encode(text)
    assert [1, *ids, 2] == tokenizer.encode(text)
    value = adapter.score([ids])[0]
    print(f"torch={torch.__version__} device={next(adapter.network.parameters()).device} "
          f"tokens={len(ids)+2} reference={reference:.10f} adapter={value:.10f} "
          f"abs_delta={abs(reference-value):.9g}")
    assert abs(reference-value) < 1e-5


if __name__ == "__main__":
    compare((DEFAULT.parents[1] / "fixtures/demo.txt").read_text("utf-8"))
