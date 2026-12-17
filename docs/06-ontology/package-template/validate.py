#!/usr/bin/env python3
"""本体包结构校验器（轻量版）

用法:
    python3 validate.py --package <包目录>
    python3 validate.py --package <包目录> --json

只依赖 PyYAML。检查的是**结构和不变量**，不检查业务对错：
- 必填文件是否存在
- 每条资产的必填字段、ID 格式、名称/描述长度
- 状态码值是否合法
- 分层红线（概念层/词条层/两个世界文件里不许出现 SQL 或物理表字段）
- 词条引用的概念是否存在
- 词条是否有证据
- 未发布的资产是否写了 pending_item
- 已发布的资产是否有 owner
- 孤儿概念（没有任何词条引用的概念）→ WARN

退出码：0 = 通过（可能含 WARN），1 = 有 ERROR。
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("需要 PyYAML：pip install pyyaml")

# ---------- 常量 ----------

REQUIRED_FILES = [
    "README.md",
    "concepts.yaml",
    "term_facts.yaml",
    "semantic_framework.yaml",
    "bindings.yaml",
]

# 分层红线：这些文件里不许出现 SQL 痕迹
SEMANTIC_LAYER_FILES = [
    "user_objective_world.yaml",
    "business_operating_world.yaml",
    "concepts.yaml",
    "term_facts.yaml",
]

SQL_PATTERNS = [
    r"\bselect\b",
    r"\bfrom\s+\w+\.\w+",
    r"\bjoin\b",
    r"\bgroup\s+by\b",
    r"\border\s+by\b",
    r"\binsert\s+into\b",
    r"\bcreate\s+table\b",
    r"\balter\s+table\b",
]

# 禁止出现在语义层文件里的键
FORBIDDEN_KEYS = {"table", "tables", "field", "fields", "column", "columns", "ddl", "sql"}

ID_RE = re.compile(r"^[a-z][a-z0-9_-]*$")

ENUMS = {
    "publish_status": {"draft", "pending_confirm", "published", "offline"},
    "evidence_status": {"unread", "read", "conflict"},
    "confirm_status": {"pending_confirm", "confirmed", "rejected"},
}

NAME_PREFIX_HINT = ("concept-", "term-", "rel-", "sem-", "bind-", "tbl-")


class Report:
    def __init__(self):
        self.errors = []
        self.warns = []

    def err(self, code, where, msg):
        self.errors.append({"level": "ERROR", "code": code, "where": where, "msg": msg})

    def warn(self, code, where, msg):
        self.warns.append({"level": "WARN", "code": code, "where": where, "msg": msg})

    @property
    def ok(self):
        return not self.errors


def load(pkg: Path, fname: str, rep: Report):
    p = pkg / fname
    if not p.exists():
        return None
    try:
        with p.open(encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception as e:  # noqa: BLE001
        rep.err("yaml:parse", fname, f"YAML 解析失败：{e}")
        return None


def get_assets(doc, key):
    """兼容 {key: [...]} 和直接 [...] 两种写法。"""
    if doc is None:
        return []
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        v = doc.get(key)
        if isinstance(v, list):
            return v
        # 兜底：取第一个 list 值
        for v2 in doc.values():
            if isinstance(v2, list):
                return v2
    return []


def walk_keys(node, found):
    if isinstance(node, dict):
        for k, v in node.items():
            found.add(str(k))
            walk_keys(v, found)
    elif isinstance(node, list):
        for it in node:
            walk_keys(it, found)


def walk_strings(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for v in node.values():
            walk_strings(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_strings(v, out)


def check_asset(a, where, rep: Report, require_prefix=True):
    if not isinstance(a, dict):
        rep.err("asset:type", where, "资产必须是字典")
        return None
    aid = a.get("id")
    if not aid:
        rep.err("asset:required_fields", where, "缺少 id")
        return None
    if not isinstance(aid, str) or not ID_RE.match(aid):
        rep.err("asset:id_pattern", f"{where}/{aid}", "id 需匹配 ^[a-z][a-z0-9_-]*$")
    if len(str(aid)) > 100:
        rep.err("asset:id_length", f"{where}/{aid}", "id 超过 100 字符")
    if require_prefix and not str(aid).startswith(NAME_PREFIX_HINT):
        rep.warn("asset:id_prefix", f"{where}/{aid}", "id 建议带类型前缀（concept-/term-/rel-/sem-/bind-/tbl-）")

    name = a.get("name")
    if not name:
        rep.err("asset:required_fields", f"{where}/{aid}", "缺少 name")
    else:
        if len(str(name)) > 50:
            rep.err("asset:name_length", f"{where}/{aid}", "name 超过 50 字符")
        if "," in str(name) or "，" in str(name):
            rep.err("asset:name_comma", f"{where}/{aid}", "name 不能用逗号列多个名称")

    desc = a.get("description")
    if desc is not None and len(str(desc)) > 500:
        rep.err("asset:desc_length", f"{where}/{aid}", "description 超过 500 字符")

    for field, allowed in ENUMS.items():
        val = a.get(field)
        if val is None:
            rep.err("asset:required_fields", f"{where}/{aid}", f"缺少 {field}")
        elif val not in allowed:
            rep.err("registry:enum_values", f"{where}/{aid}", f"{field}={val} 不在码值表 {sorted(allowed)}")

    # 未发布/待确认 → 必须写 pending_item
    pub = a.get("publish_status")
    conf = a.get("confirm_status")
    if (pub and pub != "published") or conf == "pending_confirm":
        if not a.get("pending_item"):
            rep.err("pending:pending_item_required", f"{where}/{aid}", "未发布或待确认，必须写 pending_item")

    # 已发布 → 必须有业务负责人
    if pub == "published":
        ob = a.get("owner_business")
        if not ob or ob == "pending":
            rep.err("owner:required_for_published", f"{where}/{aid}", "published 必须有 owner_business（写 ERP）")
    return aid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True, help="本体包目录")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    pkg = Path(args.package).expanduser().resolve()
    rep = Report()

    if not pkg.is_dir():
        rep.err("package:missing", str(pkg), "目录不存在")
        emit(rep, args.json, {})
        return 1

    # 1 必填文件
    for f in REQUIRED_FILES:
        if not (pkg / f).exists():
            rep.err("package:required_files", f, "缺少必填文件")

    # 2 加载
    docs = {f: load(pkg, f, rep) for f in [
        "concepts.yaml", "term_facts.yaml", "semantic_framework.yaml",
        "bindings.yaml", "table_semantics.yaml",
        "user_objective_world.yaml", "business_operating_world.yaml",
    ]}

    # 3 分层红线：不许有 SQL / 物理字段键
    for f in SEMANTIC_LAYER_FILES:
        doc = docs.get(f)
        if doc is None:
            continue
        keys = set()
        walk_keys(doc, keys)
        bad_keys = keys & FORBIDDEN_KEYS
        if bad_keys:
            rep.err("layering:forbidden_keys", f, f"语义层出现物理字段键：{sorted(bad_keys)}（物理信息只许放 bindings/table_semantics）")
        strs = []
        walk_strings(doc, strs)
        for s in strs:
            for pat in SQL_PATTERNS:
                if re.search(pat, s, re.IGNORECASE):
                    rep.err("layering:no_sql", f, f"语义层出现 SQL 痕迹（{pat}）：{s[:60]}")
                    break

    # 4 概念
    concept_ids = set()
    for i, c in enumerate(get_assets(docs.get("concepts.yaml"), "concepts")):
        cid = check_asset(c, "concepts.yaml", rep)
        if cid:
            if cid in concept_ids:
                rep.err("asset:duplicate_id", "concepts.yaml", f"id 重复：{cid}")
            concept_ids.add(cid)

    # 5 词条
    term_ids = set()
    referenced_concepts = set()
    for i, t in enumerate(get_assets(docs.get("term_facts.yaml"), "terms")):
        tid = check_asset(t, "term_facts.yaml", rep)
        if tid:
            if tid in term_ids:
                rep.err("asset:duplicate_id", "term_facts.yaml", f"id 重复：{tid}")
            term_ids.add(tid)
        refs = t.get("concept_refs") or []
        if not refs:
            rep.err("term:concept_refs_required", f"term_facts.yaml/{tid}", "词条必须写 concept_refs")
        for r in refs:
            referenced_concepts.add(r)
            if r not in concept_ids:
                rep.err("term:concept_refs_exists", f"term_facts.yaml/{tid}", f"引用的概念不存在：{r}")
        if not t.get("evidence"):
            rep.err("term:evidence_required", f"term_facts.yaml/{tid}", "词条必须有 evidence（原文出处/需求ID/DDL）")

    # 6 孤儿概念
    for cid in sorted(concept_ids - referenced_concepts):
        rep.warn("graph:orphan_concept", "concepts.yaml", f"概念没有任何词条引用：{cid}")

    # 7 语义层引用
    sem_term_refs = set()
    for s in get_assets(docs.get("semantic_framework.yaml"), "semantics"):
        sid = check_asset(s, "semantic_framework.yaml", rep)
        tr = s.get("term_ref")
        if tr:
            sem_term_refs.add(tr)
            if tr not in term_ids:
                rep.err("semantic:term_ref_exists", f"semantic_framework.yaml/{sid}", f"term_ref 不存在：{tr}")
        if not s.get("aggregation"):
            rep.warn("semantic:aggregation_missing", f"semantic_framework.yaml/{sid}", "没写 aggregation（怎么算）")

    # 8 绑定
    for b in get_assets(docs.get("bindings.yaml"), "bindings"):
        bid = check_asset(b, "bindings.yaml", rep)
        tr = b.get("term_ref")
        if tr and tr not in term_ids:
            rep.err("bindings:term_ref_exists", f"bindings.yaml/{bid}", f"term_ref 不存在：{tr}")
        if not b.get("evidence"):
            rep.err("bindings:evidence_required", f"bindings.yaml/{bid}", "绑定必须有 evidence")
        tbl = b.get("table")
        if tbl and str(tbl).count(".") != 2:
            rep.warn("bindings:table_format", f"bindings.yaml/{bid}", f"table 建议写全 库.表（或 db.schema.table）：{tbl}")

    # 9 表卡
    for t in get_assets(docs.get("table_semantics.yaml"), "tables"):
        tid = check_asset(t, "table_semantics.yaml", rep)
        if not t.get("row_grain"):
            rep.warn("tablesemantics:row_grain", f"table_semantics.yaml/{tid}", "表卡没写 row_grain（一行是什么）")

    emit(rep, args.json, {
        "package": str(pkg),
        "concepts": len(concept_ids),
        "terms": len(term_ids),
        "semantics": len(sem_term_refs),
        "errors": len(rep.errors),
        "warns": len(rep.warns),
    })
    return 0 if rep.ok else 1


def emit(rep: Report, as_json: bool, stats: dict):
    if as_json:
        print(json.dumps({
            "ok": rep.ok,
            "stats": stats,
            "errors": rep.errors,
            "warns": rep.warns,
        }, ensure_ascii=False, indent=2))
        return
    print("=" * 60)
    print("本体包结构校验")
    print("=" * 60)
    if stats:
        print(f"包目录 : {stats.get('package')}")
        print(f"概念 {stats.get('concepts')} ｜ 词条 {stats.get('terms')} ｜ 语义 {stats.get('semantics')}")
    for w in rep.warns:
        print(f"[WARN]  {w['code']:32s} {w['where']}: {w['msg']}")
    for e in rep.errors:
        print(f"[ERROR] {e['code']:32s} {e['where']}: {e['msg']}")
    print("-" * 60)
    if rep.ok:
        print(f"结果：PASS（{len(rep.warns)} 个 WARN）")
    else:
        print(f"结果：FAIL（{len(rep.errors)} 个 ERROR / {len(rep.warns)} 个 WARN）")


if __name__ == "__main__":
    sys.exit(main())
