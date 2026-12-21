"""GPU 를 쓰기 직전에 Chandra OCR worker 에게 비켜 달라는 신호를 세운다 (356).

이 서버의 GPU(RTX 3060 Ti 8 GB)를 Chandra OCR worker(`koprifossillab/chandra-ocr-worker`
0.2.0~)와 나눠 쓴다. **DiaRUGA 가 우선이다.** worker 는 신호 파일이 있으면 1~2초 안에
모델을 내리고 GPU 메모리를 비우며, 파일이 없고 GPU 가 300초 동안 비어 있으면 다시
올라온다.

**메모리 변화만 보고 비키게 두지 않는다.** worker 가 그것으로도 비키지만 ~5초가 걸리고,
그 사이에 SAM2 가 자리를 못 찾아 OOM 으로 죽는다. 그래서 **쓰기 직전에** 신호를 세우고,
`nvidia-smi` 의 `memory.free` 가 필요량 이상이 될 때까지 기다린 뒤에 들어간다.

- 신호 자리는 `DIARUGA_GPU_YIELD` 다(배포 compose 가 `/srv/chandra-ocr-worker/signal/yield`
  를 준다). **비어 있으면 아무것도 안 한다** — 개발 트리·시험은 이 갈래다.
- 신호 폴더가 없으면(worker 를 안 쓰는 호스트) 한 줄 적고 그냥 간다. 폴더를 만들지
  않는다 — 남의 자리다.
- **기다림에는 상한이 있다**(기본 60초). 넘으면 크게 적고 그대로 들어간다. 프레임마다
  OOM 을 다시 하는 갈래가 `segment_diatoms` 에 있고, GPU 를 쥔 것이 worker 가 아닐 수도
  있어 영영 기다리는 쪽이 더 나쁘다.
- **끝나거나 실패해도 지운다** — `finally` 에서. `timeout` 이 보내는 SIGTERM 도
  `SystemExit` 로 바꿔 `finally` 가 돌게 한다. SIGKILL 은 못 막는다 — 남은 신호는
  `poll_nas.sh` 가 GPU 잠금이 비어 있을 때 걷는다.

torch·Django 를 임포트하지 않는다 — 호스트 venv 의 시험이 그대로 돈다.
"""
import contextlib
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

# 엔진마다 들어가기 전에 비어 있어야 하는 VRAM(MiB). SAM2 는 `--points-per-batch 16`
# 에서 6.05 GiB 까지 오른다(P03). YOLO 4.1차 추론은 0.71 GiB 라(HANDOFF 8.1) 넉넉히 2 GiB.
NEED_MIB = {"sam2": 6144, "yolo": 2048}
WAIT_S = 60.0


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def yield_path() -> Path | None:
    p = os.environ.get("DIARUGA_GPU_YIELD", "").strip()
    return Path(p) if p else None


def need_mib(backend: str) -> int:
    env = os.environ.get("DIARUGA_GPU_NEED_MIB", "").strip()
    if env:
        return int(env)
    return NEED_MIB.get(backend, NEED_MIB["sam2"])


def free_mib() -> int | None:
    """첫 GPU 의 빈 메모리(MiB). 못 읽으면 None — 그때는 기다리지 않는다."""
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    first = out.stdout.strip().splitlines()[:1]
    try:
        return int(first[0].strip()) if first else None
    except ValueError:
        return None


def _raise_signal(path: Path) -> None:
    # 반쯤 쓴 파일이 보일 일은 없지만(worker 는 있는지만 본다) 내용은 사람이 읽는다 —
    # 누가 언제 세웠는지. 임시 이름으로 쓰고 바꿔 단다.
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    tmp.write_text(f"DiaRUGA pid={os.getpid()} host={socket.gethostname()} "
                   f"at={time.strftime('%F %T')}\n", encoding="utf-8")
    os.replace(tmp, path)


def wait_for_free(need: int, wait_s: float, free=free_mib, sleep=time.sleep,
                  clock=time.monotonic) -> bool:
    """빈 메모리가 need 이상이 되면 True. 상한을 넘기거나 못 읽으면 False."""
    start = clock()
    first = None
    while True:
        got = free()
        if got is None:
            _log("  GPU 빈 메모리를 못 읽었다 (nvidia-smi) — 기다리지 않고 간다")
            return False
        if first is None:
            first = got
        if got >= need:
            if got != first:
                _log(f"  GPU 가 비었다: {first} → {got} MiB ({clock() - start:.0f}초)")
            return True
        if clock() - start >= wait_s:
            _log(f"!! GPU 가 {wait_s:.0f}초 지나도 비지 않았다 — 빈 메모리 {got} MiB < "
                 f"필요 {need} MiB. 그대로 간다 (OOM 이면 프레임마다 다시 한다). "
                 f"nvidia-smi 로 무엇이 쥐고 있는지 볼 것")
            return False
        sleep(1.0)


@contextlib.contextmanager
def held(need: int, wait_s: float | None = None, path: Path | None = None,
         free=free_mib, sleep=time.sleep):
    """이 블록 동안 worker 에게 비켜 달라는 신호를 세워 둔다."""
    path = path if path is not None else yield_path()
    if wait_s is None:
        wait_s = float(os.environ.get("DIARUGA_GPU_YIELD_WAIT", WAIT_S))
    if path is None:
        yield
        return
    if not path.parent.is_dir():
        _log(f"  양보 신호 폴더가 없다 ({path.parent}) — 신호 없이 간다")
        yield
        return

    # SIGTERM 을 SystemExit 로 — `finally` 가 돌아 신호가 안 남는다.
    # 주 스레드에서만 걸 수 있다(시험 러너가 다른 스레드일 수 있어 막지 않는다).
    old = None
    try:
        old = signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    except ValueError:
        old = None
    try:
        _raise_signal(path)
        _log(f"  GPU 양보 신호를 세웠다: {path}")
        wait_for_free(need, wait_s, free=free, sleep=sleep)
        yield
    finally:
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        if old is not None:
            signal.signal(signal.SIGTERM, old)
