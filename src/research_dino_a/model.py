"""The release manifest is part of the application, never supplied by a pack."""
import hashlib
import json
import sys
from .storage import local_path
from pathlib import Path

SPEC = json.loads(Path(__file__).with_name("registry.json").read_text("utf-8"))["desklib"]
MODULE = Path(__file__).resolve()
if getattr(sys, "frozen", False):
    ROOT = Path(sys.executable).parent
elif MODULE.parents[1].name == "src":
    ROOT = MODULE.parents[2]
else:
    ROOT = MODULE.parents[1]
DEFAULT = ROOT / "models" / "desklib"
UNAVAILABLE = "Model unavailable. Select a complete, verified Desklib Academic v1.01 folder."


class ModelError(Exception):
    pass


class Cancelled(Exception):
    pass


def validate(folder, cancel=lambda: False):
    try:
        folder = local_path(folder)
        # Reject extra files too. No supplemental tokenizer or model configuration.
        if {p.name for p in folder.iterdir()} != set(SPEC["files"]):
            raise ModelError(UNAVAILABLE)
        for name, digest in SPEC["files"].items():
            path = folder / name
            if not path.is_file() or path.is_symlink():
                raise ModelError(UNAVAILABLE)
            sha = hashlib.sha256()
            with path.open("rb") as stream:
                while block := stream.read(4 << 20):
                    if cancel():
                        raise Cancelled
                    sha.update(block)
            if sha.hexdigest() != digest:
                raise ModelError(UNAVAILABLE)
        return folder.resolve()
    except OSError:
        raise ModelError(UNAVAILABLE) from None


def load_state(network, tensors):
    for name, shape in (("classifier.weight", (1, 1024)), ("classifier.bias", (1,))):
        if name not in tensors or tuple(tensors[name].shape) != shape:
            raise ModelError(UNAVAILABLE)
    network.load_state_dict(tensors, strict=True, assign=True)


class Desklib:
    budget = SPEC["max_tokens"] - SPEC["special_tokens"]

    def __init__(self, folder=DEFAULT, threads=4, cancel=lambda: False):
        folder = validate(folder, cancel)
        try:
            import torch
            from safetensors.torch import load_file
            from transformers import DebertaV2Config, DebertaV2Model, DebertaV2TokenizerFast
            from transformers.modeling_utils import no_init_weights

            torch.set_num_threads(threads)
            cfg = DebertaV2Config.from_json_file(str(folder / "config.json"))
            tok = DebertaV2TokenizerFast.from_pretrained(str(folder), local_files_only=True)
            if (cfg.max_position_embeddings, tok.pad_token_id, tok.cls_token_id,
                    tok.sep_token_id, tok.padding_side, tok.num_special_tokens_to_add(False)) != (
                    SPEC["max_tokens"], 0, 1, 2, "right", SPEC["special_tokens"]):
                raise ModelError(UNAVAILABLE)
            if cancel():
                raise Cancelled
            with no_init_weights():
                network = torch.nn.Module()
                network.model = DebertaV2Model(cfg)
                network.classifier = torch.nn.Linear(cfg.hidden_size, 1)
            load_state(network, load_file(str(folder / "model.safetensors"), device="cpu"))
            self.network = network.cpu().eval()
            self.tokenizer = tok
        except (Cancelled, MemoryError):
            raise
        except Exception:
            raise ModelError(UNAVAILABLE) from None

    def encode(self, text):
        return self.tokenizer.encode(text, add_special_tokens=False, truncation=False)

    def score(self, batch):
        import torch
        if not batch or any(not ids or len(ids) > self.budget for ids in batch):
            raise ValueError("Passage outside model token budget.")
        rows = [self.tokenizer.build_inputs_with_special_tokens(ids) for ids in batch]
        width = max(map(len, rows))
        inputs = torch.zeros((len(rows), width), dtype=torch.long, device="cpu")
        mask = torch.zeros_like(inputs)
        for i, row in enumerate(rows):
            inputs[i, :len(row)] = torch.tensor(row, device="cpu")
            mask[i, :len(row)] = 1
        with torch.inference_mode():
            states = self.network.model(input_ids=inputs, attention_mask=mask).last_hidden_state
            weights = mask.unsqueeze(-1).to(states.dtype)
            mean = (states * weights).sum(1) / weights.sum(1).clamp_min(1e-9)
            return self.network.classifier(mean).sigmoid().flatten().tolist()
