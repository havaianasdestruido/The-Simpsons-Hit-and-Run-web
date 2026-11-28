#!/usr/bin/env python3
"""
PHASE 00 — baseline / auditoria automatizada do repositório.

Gera números reproduzíveis para docs/ARCHITECTURE.md e docs/PLATFORM_DEPS.md.
Não depende de nenhuma biblioteca da engine: só lê a árvore do repositório.

Uso:
    python3 baseline/tools/audit.py                # relatório em texto no stdout
    python3 baseline/tools/audit.py --json out.json

O que ele mede:
  1. contagens de arquivos/LOC por diretório
  2. headers #include que NÃO existem no repositório (engine ausente)
  3. macros de plataforma (RAD_WIN32 / RAD_PS2 / RAD_GAMECUBE / RAD_XBOX)
  4. APIs Win32/DirectX referenciadas e padrões de MSVC antigo
  5. inventário e validação estrutural dos .p3d (magic, header, walk até EOF)
  6. inventário dos .mfk (scripts de missão)
  7. presença/ausência de .rcf/.rsd/.rmv (assets não distribuídos)
  8. budgets de heap por plataforma extraídos de memory/srrmemory.cpp
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "game", "code")
ART = os.path.join(ROOT, "game", "build", "art")

SRC_EXT = (".cpp", ".h", ".hpp", ".c")
PLATFORM_MACROS = (
    "RAD_WIN32", "RAD_PS2", "RAD_GAMECUBE", "RAD_XBOX", "RAD_PC", "RAD_MW",
    "RAD_DEMO", "RAD_E3", "RAD_DEBUG", "RAD_TUNE", "RAD_RELEASE",
    "WIN32", "_WIN32", "_XBOX", "NDEBUG", "DEBUGWATCH", "FINAL", "SHOW_MOVIES", "PAL",
)
WIN_API = (
    "CreateWindow", "CreateWindowEx", "RegisterClass", "PeekMessage", "TranslateMessage",
    "DispatchMessage", "SetTimer", "KillTimer", "timeGetTime", "QueryPerformanceCounter",
    "QueryPerformanceFrequency", "CreateThread", "WaitForSingleObject", "CreateMutex",
    "MessageBox", "LoadLibrary", "GetProcAddress", "GetPrivateProfileString",
    "WritePrivateProfileString", "GetSystemMetrics", "ClipCursor", "SetCursorPos",
    "GetCursorPos", "ShowCursor", "DirectInput8Create", "GetModuleFileName",
    "GlobalMemoryStatus", "FindWindow", "SetForegroundWindow", "AdjustWindowRect",
)
SYSTEM_HEADERS = (
    "windows.h", "dinput.h", "dsound.h", "d3d8.h", "d3d9.h", "xtl.h", "crtdbg.h",
    "malloc.h", "typeinfo.h", "mmsystem.h", "winmm.h", "bink.h",
    "dolphin.h", "eekernel.h", "eetypes.h", "libcdvd.h", "libgraph.h", "libpad.h",
    "libscf.h", "libsn.h", "libmtap.h", "liblgdev.h", "sifcmd.h", "sifdev.h", "sifrpc.h",
    "maya/mpoint.h",
)


def iter_sources():
    for dirpath, _dirs, files in os.walk(CODE):
        for f in files:
            if f.lower().endswith(SRC_EXT):
                yield os.path.join(dirpath, f)


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def count_lines(path):
    try:
        with open(path, "r", errors="ignore") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


# --------------------------------------------------------------------------- 1
def tracked_files():
    """Lista de arquivos rastreados pelo git (fonte de verdade); fallback: walk."""
    try:
        import subprocess
        res = subprocess.run(["git", "-C", ROOT, "ls-files"],
                             capture_output=True, text=True, check=True)
        files = [line for line in res.stdout.splitlines() if line]
        if files:
            return files
    except Exception:  # pragma: no cover - sem git no ambiente
        pass
    files = []
    for dirpath, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        for n in names:
            files.append(os.path.relpath(os.path.join(dirpath, n), ROOT))
    return files


def file_inventory():
    out = {"files_total": 0, "loc_game_code": 0, "by_ext": Counter(), "by_area": Counter()}
    out["files_total"] = len(tracked_files())
    out["files_tracked"] = out["files_total"]
    for p in iter_sources():
        out["loc_game_code"] += count_lines(p)
        out["by_ext"][os.path.splitext(p)[1].lower()] += 1
        out["by_area"][rel(p).split("/")[2]] += 1
    return out


# --------------------------------------------------------------------------- 2
def include_analysis():
    includes = Counter()
    per_include_files = defaultdict(set)
    for p in iter_sources():
        with open(p, errors="ignore") as fh:
            text = fh.read()
        for m in re.finditer(r'#include\s*[<"]([^">]+)[">]', text):
            inc = m.group(1).replace("\\", "/")
            includes[inc] += 1
            per_include_files[inc].add(rel(p))

    # índice case-insensitive do que existe em game/code
    present = set()
    for dirpath, _dirs, files in os.walk(CODE):
        for f in files:
            present.add(rel(os.path.join(dirpath, f)).replace("game/code/", "").lower())

    missing = []
    for inc in includes:
        key = inc.lower()
        if key.startswith("../"):
            continue
        if key not in present:
            missing.append(inc)

    engine_prefixes = ("p3d/", "pddi/", "simcommon/", "simcollision/", "simphysics/",
                       "sim/", "choreo/", "poser/", "radload/", "radmusic/", "scrooby/")
    engine_names = re.compile(
        r"^(rad(debug|debugwatch|debugconsole|debugcommunication|file|memory|memorymonitor|"
        r"object|objectlist|objectbtree|thread|time|platform|string|key|factory|linkedclass|"
        r"namespace|textdisplay|typeinfo|typeinfoutil|sound|sound_hal|sound_win32|sound_xbox|"
        r"sound_ps2|sound_gcn|movie2|script|load|math|options|controller|dbgcon|"
        r"soundmath|movie))|^(page|screen|group|text|sprite|layer|resourcemanager|project)\.h$"
    )
    absent_engine = sorted(i for i in missing if i.startswith(engine_prefixes) or engine_names.match(i))
    return {
        "distinct_includes": len(includes),
        "top_includes": includes.most_common(25),
        "absent_headers": sorted(missing),
        "absent_count": len(missing),
        "absent_engine_headers": absent_engine,
        "absent_engine_count": len(absent_engine),
    }


# --------------------------------------------------------------------------- 3
def macro_analysis():
    per_macro = Counter()
    per_macro_files = defaultdict(set)
    for p in iter_sources():
        with open(p, errors="ignore") as fh:
            text = strip_comments(fh.read())
        for macro in PLATFORM_MACROS:
            n = len(re.findall(r"\b" + re.escape(macro) + r"\b", text))
            if n:
                per_macro[macro] += n
                per_macro_files[macro].add(rel(p))
    return {
        "counts": dict(per_macro.most_common()),
        "files": {k: len(v) for k, v in sorted(per_macro_files.items())},
    }


# --------------------------------------------------------------------------- 4
def platform_api_analysis():
    api = Counter()
    api_files = defaultdict(set)
    patterns = {
        "windows.h include": r'#include\s*[<"]windows\.h[">]',
        "dinput.h include": r'#include\s*[<"]dinput\.h[">]',
        "throw() spec": r"\bthrow\s*\(",
        "std::binary_function": r"std::binary_function",
        "__int64": r"\b__int64\b",
        "__attribute__": r"__attribute__\s*\(",
        "__asm": r"\b__asm\b",
        "__declspec": r"\b__declspec\b",
        "__stdcall": r"\b__stdcall\b",
        "register storage": r"\bregister\s+(?:unsigned\s+|signed\s+)?[A-Za-z_]\w*\s*[;=,)]",
        "alloca(": r"\balloca\s*\(",
        "#pragma pack": r"#pragma\s+pack",
        "#pragma warning": r"#pragma\s+warning",
        "#pragma error": r"#pragma\s+error",
        "reinterpret_cast": r"reinterpret_cast",
        "dynamic_cast": r"dynamic_cast",
        "const_cast": r"const_cast",
        "goto": r"\bgoto\b",
        "strcpy/sprintf family": r"\b(?:strcpy|strncpy|strcat|sprintf|vsprintf|gets)\s*\(",
        "placement new (GMA_)": r"new\s*\(\s*GMA_\w+",
        "operator delete (GMA_)": r"delete\s*\(\s*GMA_\w+",
    }
    for p in iter_sources():
        with open(p, errors="ignore") as fh:
            text = fh.read()
        code = strip_comments(text)
        for label, pat in patterns.items():
            n = len(re.findall(pat, code))
            if n:
                api[label] += n
                api_files[label].add(rel(p))
        for name in WIN_API:
            n = len(re.findall(r"\b" + re.escape(name) + r"\b", code))
            if n:
                api["win32:" + name] += n
                api_files["win32:" + name].add(rel(p))
    for hdr in SYSTEM_HEADERS:
        n = 0
        for p in iter_sources():
            with open(p, errors="ignore") as fh:
                if re.search(r'#include\s*[<"]' + re.escape(hdr) + r'[">]', fh.read(), re.I):
                    n += 1
                    api_files["hdr:" + hdr].add(rel(p))
        if n:
            api["hdr:" + hdr] = n
    return {"counts": dict(api.most_common()), "files": {k: len(v) for k, v in api_files.items()}}


# --------------------------------------------------------------------------- 5
def p3d_inventory():
    files = []
    for dirpath, _dirs, names in os.walk(ART):
        for n in names:
            if n.lower().endswith(".p3d"):
                files.append(os.path.join(dirpath, n))
    root_ids = Counter()
    chunk_ids = Counter()
    clean = 0
    bad = []
    total_bytes = 0
    sizes = []
    for p in files:
        try:
            with open(p, "rb") as fh:
                d = fh.read()
        except OSError as exc:  # pragma: no cover
            bad.append((rel(p), "read:" + str(exc)))
            continue
        total_bytes += len(d)
        sizes.append(len(d))
        if d[:3] != b"P3D":
            bad.append((rel(p), "magic"))
            continue
        header_len = struct.unpack_from("<I", d, 4)[0]
        file_size = struct.unpack_from("<I", d, 8)[0]
        off = header_len
        n = 0
        ok = True
        while off + 12 <= len(d):
            cid, dsize, tsize = struct.unpack_from("<III", d, off)
            if tsize < 12 or off + tsize > len(d):
                ok = False
                break
            chunk_ids[cid] += 1
            if n == 0:
                root_ids[cid] += 1
            n += 1
            off += tsize
        if ok and off == len(d) and n > 0 and file_size == len(d):
            clean += 1
        else:
            bad.append((rel(p), "walk"))
    sizes.sort()
    return {
        "files": len(files),
        "clean": clean,
        "bad": bad[:20],
        "bad_count": len(bad),
        "bytes": total_bytes,
        "min_size": sizes[0] if sizes else 0,
        "median_size": sizes[len(sizes) // 2] if sizes else 0,
        "max_size": sizes[-1] if sizes else 0,
        "root_chunk_ids": {hex(k): v for k, v in root_ids.most_common(12)},
        "chunk_ids_top": {hex(k): v for k, v in chunk_ids.most_common(20)},
    }


# --------------------------------------------------------------------------- 6
def mfk_inventory():
    files = []
    for dirpath, _dirs, names in os.walk(ART):
        for n in names:
            if n.lower().endswith(".mfk"):
                files.append(os.path.join(dirpath, n))
    commands = Counter()
    bytes_total = 0
    for p in files:
        try:
            with open(p, "rb") as fh:
                raw = fh.read()
        except OSError:
            continue
        bytes_total += len(raw)
        text = raw.decode("latin-1", "ignore")
        for m in re.finditer(r"^\s*([A-Za-z_]\w*)\s*\(", text, re.M):
            commands[m.group(1)] += 1
    return {
        "files": len(files),
        "bytes": bytes_total,
        "distinct_commands": len(commands),
        "top_commands": commands.most_common(25),
    }


# --------------------------------------------------------------------------- 7
def content_presence():
    present = Counter()
    for dirpath, _dirs, names in os.walk(ROOT):
        if "/.git" in dirpath:
            continue
        for n in names:
            present[os.path.splitext(n)[1].lower()] += 1
    wanted = [".rcf", ".rsd", ".rmv", ".p3d", ".mfk", ".vag", ".ss2", ".adp",
              ".bmp", ".tga", ".png", ".jpg", ".dds", ".typ"]
    return {ext: present.get(ext, 0) for ext in wanted}


# --------------------------------------------------------------------------- 8
def heap_budget():
    path = os.path.join(CODE, "memory", "srrmemory.cpp")
    with open(path, errors="ignore") as fh:
        text = fh.read()
    blocks = {}
    for plat in ("RAD_PS2", "RAD_GAMECUBE", "RAD_XBOX", "RAD_WIN32"):
        marker = "#elif defined (%s)" % plat if plat != "RAD_PS2" else "#if defined (RAD_PS2)"
        idx = text.find(marker)
        if idx < 0:
            continue
        end = text.find("#endif", text.find("HS_SPECIAL", idx))
        seg = text[idx: idx + 4000]
        vals = {}
        for m in re.finditer(r"const float (HS_\w+)\s*=\s*([0-9.]+)f", seg):
            vals[m.group(1)] = float(m.group(2))
        blocks[plat] = vals
    win = blocks.get("RAD_WIN32", {})
    top_level = ("HS_DEFAULT", "HS_TEMP", "HS_PERSISTENT", "HS_MUSIC",
                 "HS_AUDIO_PERSISTENT", "HS_LEVEL", "HS_DEBUG", "HS_SPECIAL")
    return {
        "per_platform_mb": blocks,
        "win32_top_level_release_mb": round(sum(win.get(k, 0) for k in top_level if k not in ("HS_DEBUG", "HS_SPECIAL")), 2),
        "win32_top_level_debug_mb": round(sum(win.get(k, 0) for k in top_level), 2),
        "wasm32_limit_mb": 4096,
    }


# --------------------------------------------------------------------------- 9
def build_artifacts():
    info = {}
    for label, sub, ext in (
        ("win32_release_obj", "game/build/win32/Release", ".obj"),
        ("win32_debug_obj", "game/build/win32/Debug", ".obj"),
        ("win32_tune_obj", "game/build/win32/Tune", ".obj"),
        ("ps2_debug_obj", "game/build/ps2/Debug", ".o"),
        ("ps2_dep_files", "game/build/ps2/Debug", ".d"),
    ):
        d = os.path.join(ROOT, sub)
        n = 0
        if os.path.isdir(d):
            n = sum(1 for f in os.listdir(d) if f.lower().endswith(ext))
        info[label] = n
    # consistência objetos × fontes
    obj_dir = os.path.join(ROOT, "game/build/win32/Release")
    objs = {os.path.splitext(f)[0].lower() for f in os.listdir(obj_dir) if f.endswith(".obj")} \
        if os.path.isdir(obj_dir) else set()
    cpps = {os.path.splitext(os.path.basename(p))[0].lower() for p in iter_sources() if p.endswith(".cpp")}
    info["cpp_without_obj"] = len(cpps - objs)
    info["obj_without_cpp"] = sorted(objs - cpps)
    # headers da engine vistos nos .d
    libs = set()
    ps2d = os.path.join(ROOT, "game/build/ps2/Debug")
    if os.path.isdir(ps2d):
        for f in os.listdir(ps2d):
            if f.endswith(".d"):
                with open(os.path.join(ps2d, f), errors="ignore") as fh:
                    for m in re.finditer(r"\.\./\.\./libs/([^ \\]+)", fh.read()):
                        libs.add(m.group(1))
    info["engine_headers_in_dep_files"] = len(libs)
    libs_by_pkg = Counter(p.split("/")[0] for p in libs)
    info["engine_headers_by_package"] = dict(libs_by_pkg.most_common())
    return info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="salva o resultado completo em JSON")
    args = ap.parse_args(argv)

    report = {
        "inventory": file_inventory(),
        "includes": include_analysis(),
        "macros": macro_analysis(),
        "platform_api": platform_api_analysis(),
        "p3d": p3d_inventory(),
        "mfk": mfk_inventory(),
        "content": content_presence(),
        "heaps": heap_budget(),
        "build": build_artifacts(),
    }

    inv = report["inventory"]
    inc = report["includes"]
    p3 = report["p3d"]
    mf = report["mfk"]
    hp = report["heaps"]
    bd = report["build"]

    print("=" * 78)
    print("PHASE 00 AUDIT —", ROOT)
    print("=" * 78)
    print(f"arquivos rastreados (git)       : {inv['files_total']}")
    print(f"LOC em game/code                : {inv['loc_game_code']}")
    print(f"fontes por extensão             : {dict(inv['by_ext'])}")
    print(f"arquivos por área               : {dict(inv['by_area'].most_common(12))}")
    print()
    print(f"#include distintos             : {inc['distinct_includes']}")
    print(f"headers exigidos e AUSENTES     : {inc['absent_count']}")
    print(f"  dos quais da engine           : {inc['absent_engine_count']}")
    print(f"  headers da engine nos .d      : {bd['engine_headers_in_dep_files']}")
    print(f"  por pacote                    : {bd['engine_headers_by_package']}")
    print()
    print("macros de plataforma           :", report["macros"]["counts"])
    print()
    print("APIs / padrões (top)           :")
    for k, v in list(report["platform_api"]["counts"].items())[:28]:
        print(f"   {v:6}  {k}")
    print()
    print(f".p3d: {p3['files']} arquivos, {p3['bytes']} bytes "
          f"(min {p3['min_size']} / mediana {p3['median_size']} / max {p3['max_size']})")
    print(f"     walk até EOF válido        : {p3['clean']} / {p3['files']}  (inválidos: {p3['bad_count']})")
    print(f"     root chunk ids             : {p3['root_chunk_ids']}")
    print(f".mfk: {mf['files']} arquivos, {mf['bytes']} bytes, {mf['distinct_commands']} comandos distintos")
    print(f"conteúdo protegido presente   : {report['content']}")
    print()
    print(f"heap Win32 top-level (release) : {hp['win32_top_level_release_mb']} MB")
    print(f"heap Win32 top-level (debug)   : {hp['win32_top_level_debug_mb']} MB")
    print(f"limite wasm32                  : {hp['wasm32_limit_mb']} MB "
          f"(folga ~{hp['wasm32_limit_mb'] / max(hp['win32_top_level_debug_mb'], 1):.0f}x)")
    print()
    print(f"objetos win32 Release          : {bd['win32_release_obj']}")
    print(f"  .cpp sem .obj                : {bd['cpp_without_obj']}")
    print(f"  .obj sem .cpp                : {bd['obj_without_cpp']}")
    print()
    print("VEREDITO: engine ausente → PHASE 01 bloqueada até a engine entrar no build.")
    print("=" * 78)

    if args.json:
        with open(args.json, "w") as fh:
            json.dump(report, fh, indent=2, default=str)
        print("JSON salvo em", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
