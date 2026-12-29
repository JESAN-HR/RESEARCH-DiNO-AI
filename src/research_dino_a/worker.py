"""Run native ML libraries outside Qt. Only one job and one pipe per scan."""
import multiprocessing as mp
import sys

from .model import Cancelled, Desklib, ModelError, UNAVAILABLE
from .scan import scan


class WorkerError(Exception):
    pass


def _infer(conn, folder, text, parts, overrides):
    attempts = []

    def offline(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.sendto"}:
            attempts.append(True)
            raise PermissionError("Network disabled")

    sys.addaudithook(offline)
    try:
        model = Desklib(folder)
        result = scan(text, model, parts=parts, overrides=overrides,
                      progress=lambda done, total: conn.send(("progress", (done, total))))
        if attempts:
            conn.send(("error", "network"))
        else:
            conn.send(("ready", result))
    except ModelError:
        conn.send(("error", "model"))
    except MemoryError:
        conn.send(("error", "memory"))
    except Exception:
        conn.send(("error", "scan"))
    finally:
        conn.close()


def run_isolated(folder, text, parts, overrides, progress, cancelled):
    if cancelled():
        raise Cancelled
    context = mp.get_context("spawn")
    recv, send = context.Pipe(duplex=False)
    proc = context.Process(target=_infer, args=(send, folder, text, parts, overrides), daemon=True)
    try:
        proc.start()
        send.close()
        while True:
            if cancelled():
                raise Cancelled
            if not recv.poll(.1):
                if not proc.is_alive():
                    break
                continue
            kind, payload = recv.recv()
            if kind == "progress":
                progress(*payload)
            elif kind == "ready":
                proc.join(10)
                if proc.exitcode != 0:
                    break
                if cancelled():
                    raise Cancelled
                return payload
            elif payload == "model":
                raise ModelError(UNAVAILABLE)
            elif payload == "memory":
                raise MemoryError
            else:
                break
    except (EOFError, OSError):
        pass
    finally:
        recv.close()
        send.close()
        if proc.pid is not None:
            if proc.is_alive():
                proc.terminate()
            proc.join()
        proc.close()
    raise WorkerError("Incomplete scan. The CPU worker stopped. Your draft is still in the reader.")
