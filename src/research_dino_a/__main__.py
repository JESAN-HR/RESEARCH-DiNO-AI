import argparse
import json
import multiprocessing
import sys
from pathlib import Path

from . import NAME, VERSION
from .scoring import LEGEND
from .storage import appears_synced, SYNC_WARNING
from .extract import InputError
from .model import DEFAULT, SPEC, Desklib, ModelError, Cancelled
from .scan import scan


def main():
    multiprocessing.freeze_support()
    parser = argparse.ArgumentParser(prog="research-dino-a", description=NAME)
    parser.add_argument("document", nargs="?", help="TXT, DOCX, PDF or - for stdin")
    parser.add_argument("--pack", default=DEFAULT, type=Path)
    parser.add_argument("--threads", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--exclude-paragraph", type=int, action="append", default=[],
                        help="Exclude one 1-based preview paragraph. Repeat as needed.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary-only", action="store_true")
    mode.add_argument("--include-excluded", action="store_true",
                      help="Explicitly include all excluded excerpts in this full report.")
    args = parser.parse_args()
    try:
        if args.document is None:
            from .desktop import launch
            return launch(args.pack)
        from .extract import read_document, Document
        doc = Document(sys.stdin.buffer.read().decode("utf-8-sig")) if args.document == "-" else read_document(Path(args.document))
        parts = doc.parts
        if any(index < 1 or index > len(parts) for index in args.exclude_paragraph):
            raise InputError("Invalid excluded paragraph. No report created.")
        model = Desklib(args.pack, args.threads)
        result = scan(doc.text, model, parts=parts,
                      overrides={i: False for i in args.exclude_paragraph})
        if args.pdf:
            from .report import export
            if appears_synced(args.pdf):
                print(SYNC_WARNING, file=sys.stderr)
            export(args.pdf, doc.text, result, args.summary_only, include_excluded=args.include_excluded)
        print(json.dumps({"app": NAME, "version": VERSION, "legend": LEGEND, "model": SPEC["name"], "device": "cpu",
                          "calibration": SPEC["calibration"], **result.summary,
                          "warning": " ".join(filter(None, (doc.warning, result.warning))),
                          "passages": [{"location": f.location, "start": f.start, "end": f.end,
                                        "words": f.words, "raw": f.raw, "status": f.status,
                                        "reason": f.reason, "manual_exclusion": f.manual_exclusion,
                                        "context": f.context, "context_location": f.context_location} for f in result.findings]}, indent=2))
        return 0
    except (ModelError, InputError) as exc:
        print(str(exc), file=sys.stderr)
    except (Cancelled, KeyboardInterrupt):
        print("Incomplete scan. Cancelled.", file=sys.stderr)
    except MemoryError:
        print("Incomplete scan. Insufficient memory.", file=sys.stderr)
    except Exception:
        print("Could not complete the operation. Check the input, model and export destination.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
