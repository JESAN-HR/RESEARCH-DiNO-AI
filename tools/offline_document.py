"""Full local CLI check on project-authored, non-sensitive English documentation."""
import contextlib
from io import BytesIO, StringIO, TextIOWrapper
import json
import os
from pathlib import Path
import socket
import sys
import tempfile


def main():
    attempts = []

    def blocked(*args, **kwargs):
        attempts.append(1)
        raise PermissionError("Network disabled")

    socket.socket.connect = socket.socket.connect_ex = socket.socket.sendto = blocked
    socket.getaddrinfo = socket.create_connection = socket.gethostbyname = blocked
    with tempfile.TemporaryDirectory() as tmp:
        for key in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HF_TOKEN_PATH", "HF_HUB_CACHE",
                    "HUGGINGFACE_HUB_CACHE", "TRANSFORMERS_CACHE"):
            os.environ.pop(key, None)
        os.environ.update(HF_HOME=tmp, TORCH_HOME=tmp)
        from research_dino_a.__main__ import main as cli
        from research_dino_a.prose import word_count
        doc = Path(__file__).resolve().parents[1] / "PRIVACY.md"
        content = doc.read_bytes()
        sys.argv = ["research-dino-a", "-"]
        sys.stdin = TextIOWrapper(BytesIO(content), encoding="utf-8")
        stdout = StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = cli()
        assert exit_code == 0 and not attempts
        result = json.loads(stdout.getvalue())
        total = word_count(content.decode("utf-8"))
        assert result["complete"] and result["device"] == "cpu"
        assert result["eligible"] + result["excluded"] == total
        assert result["shares"] is None
        scored = [p for p in result["passages"] if p["raw"] is not None]
        assert scored and all(0 <= p["raw"] <= 1 for p in scored)
        print(json.dumps(dict(complete=True, device=result["device"], total_words=total,
                              analyzed=result["eligible"], excluded=result["excluded"],
                              scored_passages=len(scored), network_attempts=len(attempts))))


if __name__ == "__main__":
    main()
