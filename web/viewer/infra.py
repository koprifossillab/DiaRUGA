"""변종·품종 표기를 읽는 규칙 — **여기 하나뿐이다** (380).

`TaxonName` 의 열쇠는 `(이명법, 종하위 표기)` 이고, 도감 항목은 적힌 이름만 들고
있다. 판정표를 뽑는 쪽(`tools/parse_taxon_names.py`)과 화면이 같은 규칙으로 읽어야
맞는다. `naming.py` 처럼 Django 를 안 부르는 순수 문자열 규칙이다.

**`AtlasEntry.infra` 칸이 아니라 적힌 이름에서 읽는다.** 색인 파서가 `form.`·`fo.` 를
안 봐서 품종 열여섯이 그 칸이 빈 채 종으로 들어 있다. `v.`·`var.` 처럼 같은 뜻의
표시도 여기서 하나로 모은다.
"""
import re

_MARK = re.compile(r"(?<![^\W\d_])(var|v|f|fo|form|forma|subsp|ssp)\."
                   r"\s*([^\W\d_](?:[\w-]*\w)?)?(\s*\?)?")
# 새로 세운 이름이라는 표시(`n. var.` · `n.f.` · `var. nov.`)는 종하위 표기가 아니다
_NEW = re.compile(r"\bn\.\s*(var|v|f|fo|form|subsp)\.|\b(var|v|f|fo|form|subsp)\.\s*nov\b\.?")
_SAME = {"v": "var", "fo": "f", "form": "f", "forma": "f", "ssp": "subsp"}
# 표시 없이 적은 변종 — 원문 캡션이 그렇다
_BARE = {"Coscinodiscus gigas diorma": "var. diorma"}


def read(name: str) -> tuple[bool, str]:
    """적힌 이름 → `(종하위인가, 열쇠)`.

    `Eunotia monodon var. major f. bidens` → `var. major f. bidens`. **저자는
    버린다**(`var. ovata IWAHASHI` → `var. ovata`). 종하위인데 열쇠가 빈 것은 이름이
    안 정해진 것이다 — `var. A` · `var. 1` · `var. moronensis?` · `aff. var. plana`.
    그런 것에는 어느 판정도 안 붙인다.
    """
    if name in _BARE:
        return True, _BARE[name]
    name = _NEW.sub("", name or "")
    parts, found, sure = [], False, True
    for m in _MARK.finditer(name):
        mark, epithet, doubt = m.groups()
        found = True
        if not epithet or len(epithet) < 3 or doubt:
            sure = False
            continue
        parts.append(f"{_SAME.get(mark, mark)}. {epithet.lower()}")
    if not found:
        return False, ""
    if re.search(r"\b(aff|cf)\.", name):
        sure = False
    return True, " ".join(parts) if sure else ""


def key(name: str) -> str:
    return read(name)[1]


def shown(name: str, infra: str = "") -> str:
    """화면에 낼 종하위 표기 — 저자까지 적힌 그대로."""
    if infra or not read(name)[0]:
        return infra or ""
    m = _MARK.search(name)
    return name[m.start():] if m else _BARE[name]
