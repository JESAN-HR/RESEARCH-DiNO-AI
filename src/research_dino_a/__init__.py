"""RESEARCH-DiNO-A! local English writing review."""

import os

NAME = "RESEARCH-DiNO-A!"
VERSION = "0.3.0"
for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_HUB_DISABLE_TELEMETRY",
            "HF_HUB_DISABLE_IMPLICIT_TOKEN", "DO_NOT_TRACK", "HF_HUB_DISABLE_PROGRESS_BARS"):
    os.environ[key] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["USE_TF"] = os.environ["USE_FLAX"] = "0"
