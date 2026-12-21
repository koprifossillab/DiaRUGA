# 356 — 검출이 GPU 를 잡기 직전에 OCR worker 에게 비켜 달라는 신호를 세운다

2026-12-21 · paleoadmin · `work/20261221-paleoadmin`

## 왜

이 서버의 GPU(RTX 3060 Ti 8 GB)를 **Chandra OCR worker**(`koprifossillab/chandra-ocr-worker`,
pmserver 쪽 · ocrserver 저장소 `worker/README.md` 「GPU 를 다른 작업과 나눠 쓰기」)와
나눠 쓰기로 했다(pm 세션 요청 · 사용자 승인). **DiaRUGA 가 우선이다.**

worker 0.2.0 은 두 가지로 비킨다.

| 무엇을 보고 | 얼마나 걸리나 |
|---|---|
| `/srv/chandra-ocr-worker/signal/yield` 파일이 있다 | 1~2초 |
| GPU 메모리를 다른 것이 쓰기 시작했다 | ~5초 |

뒤엣것만 믿으면 그 5초 사이에 SAM2 가 자리를 못 찾아 OOM 으로 죽는다 — worker(Q8_0)가
7 GiB 를 쥐고 있고 SAM2 는 `--points-per-batch 16` 에서 6.05 GiB 까지 오른다. 그래서
**쓰기 직전에 신호를 세우고, 빈 메모리가 필요량 이상이 될 때까지 기다린 뒤에** 들어간다.
파일이 없고 GPU 가 300초 비어 있으면 worker 가 다시 올라온다.

## 어디에 걸었나 — `gpu_lock()` (폴러가 아니라)

후보가 둘이었다.

1. **`deploy/poll_nas.sh` 의 4b(검출) 앞뒤** — 마운트가 필요 없고 셸의 `trap` 으로 끝난다.
2. **`pipeline/segment_diatoms.py` 의 `gpu_lock()`** — 컨테이너에 신호 폴더를 물려야 한다.

**2를 골랐다.** `gpu_lock()` 이 생긴 이유가 이미 같은 말이다 — "부르는 쪽이 기억해야
하는 일로 두지 않는다". 폴러에 걸면 손으로 돌린 검출(CLAUDE.md 「파이프라인」 의 명령,
재검출, 비교용 YOLO 묶음)이 신호 없이 GPU 를 잡는다. 이 장비에서 GPU 를 잡는 자리는
여기 하나뿐이고, 잠금과 신호가 한 자리에 있으면 "잠금을 쥔 동안 신호가 서 있다" 가
코드로 성립한다. 폴러의 4b 는 슬라이드마다·묶음마다 `segment_diatoms` 를 따로 부르므로
폴러에 걸었어도 결국 한 번 부를 때마다 세우고 걷는 것과 같다.

마운트 하나는 치를 만하다 — compose 의 `pipeline` 서비스에 같은 경로로 물렸다
(컨테이너 안팎의 경로를 같게 두는 규칙 그대로).

**다른 GPU 단계는 없다.** `group_focus_series`·`focus_stack`(OpenCV, CPU)·`scan_nas`·
`ingest_nas`·`batch_plan`·`warm_thumbs` 는 torch 를 안 부른다. 저장소에서 torch·cuda 를
부르는 것은 `segment_diatoms.py` 와 `tools/bench*.py`(벤치 — 운영에 안 간다)뿐이다.
학습은 다른 기계(jikhanserver)다.

## 어떻게

`pipeline/gpu_yield.py` (torch·Django 를 안 부른다 — 호스트 시험이 그대로 돈다):

- `DIARUGA_GPU_YIELD` 가 신호 자리다. **비어 있으면 아무것도 안 한다**(개발 트리·시험).
  배포 compose 가 `/srv/chandra-ocr-worker/signal/yield` 를 준다.
- `gpu_lock()` 이 **잠금을 잡은 뒤에** `held(need)` 로 들어간다 — 잠금을 기다리는 동안에는
  안 세운다(앞 검출이 이미 세워 두었다).
- 들어가면 파일을 세우고(누가·언제를 적는다), `nvidia-smi --query-gpu=memory.free` 가
  필요량 이상이 될 때까지 1초마다 본다. 필요량은 SAM2 6,144 MiB · YOLO 2,048 MiB
  (`DIARUGA_GPU_NEED_MIB` 로 덮는다).
- **기다림은 60초가 상한이다**(`DIARUGA_GPU_YIELD_WAIT`). 넘으면 `!!` 로 적고 **그대로
  들어간다.** GPU 를 쥔 것이 worker 가 아닐 수도 있고, 프레임마다 OOM 을 다시 하는 갈래가
  이미 있어 영영 기다리는 쪽이 더 나쁘다. nvidia-smi 를 못 읽으면 기다리지 않는다.
- **끝나거나 실패해도 걷는다** — `finally`. `timeout` 이 보내는 SIGTERM 은 기본 처리면
  `finally` 를 건너뛰므로 그동안만 `SystemExit` 로 바꿔 둔다.
- 신호 폴더가 없으면 한 줄 적고 신호 없이 간다. **폴더를 만들지 않는다** — 남의 자리다.

**SIGKILL·OOM killer 로 죽으면 신호가 남는다.** 그러면 다음 검출이 끝날 때까지(새
슬라이드가 없으면 며칠) worker 가 안 올라온다. `poll_nas.sh` 에 0단계를 더했다 — 매분
폴러 잠금을 잡은 뒤, **GPU 잠금이 비어 있으면** 남은 신호를 걷고 로그에 적는다. GPU
잠금을 쥔 채로 지우므로 그 사이에 새 검출이 신호를 세울 수 없다.

### 신호 폴더

`/srv/chandra-ocr-worker/signal/` (paleoadmin · 755). 이쪽(컨테이너 `1000:1000`)이 쓰고
worker(uid 1000)는 읽기만 한다. **호스트에 먼저 있어야 한다** — 없는데 compose 가 물리면
Docker 가 root 소유로 만들어 컨테이너가 못 쓴다(그때는 "신호 없이 간다" 갈래로 떨어진다).

## 덤 — `poll_nas.sh` 를 `main()` 으로 감쌌다

`sync_to_srv.sh` 가 221 에서 겪은 것과 같다. bash 는 스크립트를 도는 대로 읽는데
`sync_to_srv.sh` 는 `bin/poll_nas.sh` 를 `cp` 로 **제자리에서** 덮어쓴다. 폴러 한 바퀴가
몇 시간이라(지금도 `rs21-gc02_90cm` 470 시야를 돌고 있다) 도는 중에 덮어쓰일 일이 흔하다.
이번 반영은 감싸기 전 판이 돌고 있어, 새 파일을 옆에 쓰고 `mv` 로 바꿔 달았다(도는
bash 는 옛 inode 를 계속 읽는다).

## 시험

`web/viewer/tests/test_gpu_yield.py` 아홉 — 들어갈 때 서고 나갈 때 걷힌다 · 예외 뒤에도 ·
SIGTERM 뒤에도(처리기도 되돌린다) · 환경변수가 비면 아무것도 안 한다 · 폴더가 없으면 안
만든다 · 빈 메모리를 기다린다 · 상한이 있다 · 못 읽으면 안 기다린다 · 엔진별 필요량.

되살려서 잡히는지 봤다: `unlink` 를 빼면 셋이 실패, SIGTERM 처리기를 빼면 러너가
SIGTERM 으로 죽는다, 상한을 빼면 멈춘다(20초 `timeout` 에 걸렸다). 폴러 0단계는 셸에서
(잠금이 비면 걷는다 · 누가 쥐고 있으면 안 걷는다) 따로 돌려 봤다.
전체 `--exclude-tag browser` 1,377개 통과.

## 정하지 않은 것

- 필요량(6,144 / 2,048 MiB)과 상한(60초)은 짐작이다. worker 0.2.0 을 띄운 뒤 첫 검출의
  `GPU 가 비었다: a → b MiB (n초)` 줄을 보고 고친다.
- 검출이 끝나면 신호를 걷고, worker 는 300초 뒤에 올라온다. 폴러가 슬라이드·묶음 사이에서
  몇 초씩 신호를 걷는 것은 이 300초에 안 걸린다.
