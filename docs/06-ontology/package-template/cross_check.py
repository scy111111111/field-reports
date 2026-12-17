#!/usr/bin/env python3
"""跨包一致性检查：发现「同一个词，两个人起了两个名字」或「一个名字，两个意思」

单个包的校验用 validate.py（结构）。本脚本管包与包之间的事——
八个人并行抽场景时，最容易出、又最难靠肉眼看出来的问题都在这里。

用法:
    # 扫描一个根目录下的所有包（子目录里含 concepts.yaml 即视为包）
    python3 cross_check.py --root <本体根目录>

    # 只比几个指定的包
    python3 cross_check.py --packages pkg-a pkg-b pkg-c

    # 机器可读
    python3 cross_check.py --root <dir> --json

检查项:
  C1 别名冲突  —— 同一个别名指向了两个不同的规范名    ERROR（必须人工裁决）
  C2 同名不同义 —— 两个包里名字相同但描述不同        WARN（可能是重复建设，也可能口径不同）
  C3 重复词条  —— 同一个词条名出现在多个包            WARN（建议选一个作权威，其余引用）
  C4 ID 撞车   —— 不同包用了同一个 id                 WARN（收编时会互相覆盖）
  C5 孤儿概念  —— 概念没有词条引用（单包也查，这里汇总）WARN

退出码：0 = 无 ERROR，1 = 有 ERROR。
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("需要 PyYAML：pip install pyyaml")


def norm(s: str) -> str:
    """归一化：去空白、标点、全角转半角常见量词，统一小写。"""
    if s is None:
        return ""
    s = str(s).strip().lower()
    s = re.sub(r"[\s\u3000]+", "", s)
    s = re.sub(r"[（）()【】\[\]「」『』，,。.、:：;；\-_/]", "", s)
    s = s.replace("人数", "uv").replace("用户数", "uv")
    return s


def get_assets(doc, key):
    if doc is None:
        return []
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        v = doc.get(key)
        if isinstance(v, list):
            return v
        for v2 in doc.values():
            if isinstance(v2, list):
                return v2
    return []


def load_pkg(pkg: Path):
    out = {"concepts": [], "terms": []}
    for fname, key in (("concepts.yaml", "concepts"), ("term_facts.yaml", "terms")):
        p = pkg / fname
        if not p.exists():
            continue
        try:
            doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"[WARN] {pkg.name}/{fname} 解析失败：{e}", file=sys.stderr)
            continue
        for a in get_assets(doc, key):
            if isinstance(a, dict):
                a["_pkg"] = pkg.name
                out[key].append(a)
    return out


def discover(root: Path):
    pkgs = []
    for d in sorted(root.iterdir()):
        if d.is_dir() and (d / "concepts.yaml").exists():
            pkgs.append(d)
    return pkgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", help="扫描该目录下所有包")
    ap.add_argument("--packages", nargs="*", help="指定包目录")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not args.root and not args.packages:
        ap.error("需要 --root 或 --packages")

    dirs = []
    if args.root:
        dirs.extend(discover(Path(args.root).expanduser().resolve()))
    if args.packages:
        dirs.extend(Path(p).expanduser().resolve() for p in args.packages)

    if not dirs:
        print("没找到任何包（子目录里需含 concepts.yaml）")
        return 0

    pkgs = [(d.name, load_pkg(d)) for d in dirs]

    errors, warns = [], []

    # ---- 索引 ----
    # alias/norm(name) -> [(pkg, id, 规范名)]
    alias_map = defaultdict(list)
    name_map = defaultdict(list)
    id_map = defaultdict(list)
    term_name_map = defaultdict(list)
    concept_ids = {}          # pkg -> set
    referenced = defaultdict(set)

    for pkg_name, data in pkgs:
        cids = set()
        for c in data["concepts"]:
            cid = c.get("id", "?")
            cids.add(cid)
            cname = c.get("name") or ""
            id_map[cid].append((pkg_name, cname))
            name_map[norm(cname)].append((pkg_name, cid, cname, c.get("description") or ""))
            alias_map[norm(cname)].append((pkg_name, cid, cname))
            for al in (c.get("aliases") or []):
                alias_map[norm(al)].append((pkg_name, cid, cname))
                name_map[norm(al)].append((pkg_name, cid, cname, c.get("description") or ""))
        concept_ids[pkg_name] = cids
        for t in data["terms"]:
            tname = t.get("name") or ""
            term_name_map[norm(tname)].append((pkg_name, t.get("id", "?"), tname))
            for al in (t.get("aliases") or []):
                alias_map[norm(al)].append((pkg_name, t.get("id", "?"), tname))
                term_name_map[norm(al)].append((pkg_name, t.get("id", "?"), tname))
            for r in (t.get("concept_refs") or []):
                referenced[pkg_name].add(r)

    # 去重（name 与 alias 可能重合）
    for m in (alias_map, name_map, term_name_map, id_map):
        for k in list(m):
            m[k] = list(dict.fromkeys(m[k]))

    # ---- C1 别名冲突：同一别名 → 多个不同规范名 ----
    for key, items in alias_map.items():
        names = {i[2] for i in items}
        if len(names) > 1:
            detail = "；".join(f"{p}/{i}={n}" for p, i, n in items)
            errors.append({
                "code": "C1-alias_conflict",
                "key": key,
                "msg": f"同一个叫法指向 {len(names)} 个不同规范名：{detail}",
                "fix": "选一个作规范名，其余写成别名；若确实是两个概念，改叫法避免撞车",
            })

    # ---- C2 同名不同义 ----
    for key, items in name_map.items():
        if len({i[0] for i in items}) < 2:
            continue
        descs = {norm(i[3]) for i in items}
        if len(descs) > 1:
            detail = "；".join(f"{p}/{i}" for p, i, n, d in items)
            warns.append({
                "code": "C2-same_name_diff_meaning",
                "key": key,
                "msg": f"同名但描述不同：{detail}",
                "fix": "确认是同一概念（统一描述）还是两个概念（拆名或加 scope）",
            })

    # ---- C3 重复词条 ----
    for key, items in term_name_map.items():
        pkgs_hit = {i[0] for i in items}
        if len(pkgs_hit) > 1:
            detail = "；".join(f"{p}/{i}" for p, i, n in items)
            warns.append({
                "code": "C3-duplicate_term",
                "key": key,
                "msg": f"词条在 {len(pkgs_hit)} 个包重复：{detail}",
                "fix": "选一个包作权威（域内认证），其余包引用它，不要各自维护",
            })

    # ---- C4 ID 撞车 ----
    for cid, items in id_map.items():
        if len({i[0] for i in items}) > 1:
            detail = "；".join(f"{p}/{n}" for p, n in items)
            warns.append({
                "code": "C4-id_collision",
                "key": cid,
                "msg": f"不同包用了同一 id：{detail}",
                "fix": "收编时会互相覆盖，请在 id 里带上场景前缀",
            })

    # ---- C5 孤儿概念（汇总） ----
    for pkg_name, data in pkgs:
        for c in data["concepts"]:
            cid = c.get("id")
            if cid and cid not in referenced[pkg_name]:
                warns.append({
                    "code": "C5-orphan_concept",
                    "key": f"{pkg_name}/{cid}",
                    "msg": f"{pkg_name} 的概念没有任何词条引用：{cid}",
                    "fix": "补词条，或标成 planned（暂不参与检索）",
                })

    # 同一问题可能被多个键命中（如 name 与 alias 指向同一对象），按内容去重
    def dedup(items):
        seen, out = set(), []
        for it in items:
            k = (it["code"], it["msg"])
            if k in seen:
                continue
            seen.add(k)
            out.append(it)
        return out

    errors, warns = dedup(errors), dedup(warns)

    report = {
        "ok": len(errors) == 0,
        "packages": [p for p, _ in pkgs],
        "counts": {
            "packages": len(pkgs),
            "concepts": sum(len(d["concepts"]) for _, d in pkgs),
            "terms": sum(len(d["terms"]) for _, d in pkgs),
            "errors": len(errors),
            "warns": len(warns),
        },
        "errors": errors,
        "warns": warns,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print("跨包一致性检查")
        print("=" * 70)
        print(f"包：{'、'.join(report['packages'])}")
        c = report["counts"]
        print(f"概念 {c['concepts']} ｜ 词条 {c['terms']} ｜ ERROR {c['errors']} ｜ WARN {c['warns']}")
        print("-" * 70)
        for e in errors:
            print(f"[ERROR] {e['code']}: {e['msg']}")
            print(f"        → {e.get('fix', '')}")
        for w in warns:
            print(f"[WARN]  {w['code']}: {w['msg']}")
            print(f"        → {w.get('fix', '')}")
        print("-" * 70)
        print("结果：" + ("PASS" if report["ok"] else "FAIL（有别名冲突，必须人工裁决）"))

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
