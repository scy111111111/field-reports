#!/usr/bin/env python3
"""
sql_guard.py —— 改表需求「结构不变项 + 最小 diff」校验器

用途：对应方法论中的 PB-REQ-CHANGE 硬约束——
      输出列顺序不变、只允许在末尾追加列、无意外删列、口径过滤未被覆盖。

用法：
    python3 sql_guard.py --baseline base.sql --candidate new.sql [--dialect hive]

退出码：0 = 全部通过；1 = 有违反项（可直接用于 CI 门禁）。

依赖：sqlglot >= 25（纯 Python，无其它依赖）
"""
import argparse
import sys

import sqlglot
from sqlglot import exp


def parse_one(sql: str, dialect: str):
    return sqlglot.parse_one(sql.strip().rstrip(";"), read=dialect)


def output_columns(sql: str, dialect: str) -> list:
    """取最外层 SELECT 的输出列名（按顺序）。"""
    root = parse_one(sql, dialect)
    query = root
    if isinstance(root, exp.Insert):
        query = root.expression
    if not isinstance(query, exp.Select):
        # 兼容带 CTE / 集合运算的情况：取最外层投影
        for sel in query.find_all(exp.Select):
            return [s.alias_or_name for s in sel.expressions]
        return []
    return [s.alias_or_name for s in query.expressions]


def where_fingerprints(sql: str, dialect: str) -> set:
    """粗粒度口径指纹：所有 WHERE 条件的规范化 SQL 片段。"""
    root = parse_one(sql, dialect)
    prints = set()
    for w in root.find_all(exp.Where):
        prints.add(w.this.sql(dialect=dialect, normalize=True, comments=False))
    return prints


def check(baseline_sql: str, candidate_sql: str, dialect: str) -> dict:
    base_cols = output_columns(baseline_sql, dialect)
    cand_cols = output_columns(candidate_sql, dialect)

    n = len(base_cols)
    prefix_same = cand_cols[:n] == base_cols
    appended = cand_cols[n:] if prefix_same else []
    removed = [c for c in base_cols if c not in cand_cols]

    base_where = where_fingerprints(baseline_sql, dialect)
    cand_where = where_fingerprints(candidate_sql, dialect)
    lost_filters = sorted(base_where - cand_where)

    violations = []
    if not prefix_same:
        violations.append(f"输出列顺序/内容被改变：baseline={base_cols} candidate={cand_cols}")
    if removed:
        violations.append(f"存在被删除的列：{removed}")
    if lost_filters:
        violations.append(f"原有过滤条件被覆盖/丢失：{lost_filters}")

    return {
        "baseline_columns": base_cols,
        "candidate_columns": cand_cols,
        "appended_columns": appended,
        "removed_columns": removed,
        "lost_filters": lost_filters,
        "pass": not violations,
        "violations": violations,
    }


def ast_edit_count(baseline_sql: str, candidate_sql: str, dialect: str) -> int:
    """兼容旧接口：返回「变更项」数量（见 change_items）。"""
    return len(change_items(baseline_sql, candidate_sql, dialect))


def change_items(baseline_sql: str, candidate_sql: str, dialect: str) -> list:
    """可解释的「变更项」清单：只数真正变了的东西。

    变更项 = 已存在列的表达式被改写 / 过滤条件变化 / 底表或连接变化。
    新增列单独统计（不算变更项，因为改表允许末尾追加）。
    """
    items = []

    base = parse_one(baseline_sql, dialect)
    cand = parse_one(candidate_sql, dialect)

    def proj_map(node):
        query = node.expression if isinstance(node, exp.Insert) else node
        if not isinstance(query, exp.Select):
            sels = list(query.find_all(exp.Select))
            query = sels[0] if sels else None
        if query is None:
            return {}
        return {
            s.alias_or_name: s.this.sql(dialect=dialect, normalize=True, comments=False)
            for s in query.expressions
        }

    base_p = proj_map(base)
    cand_p = proj_map(cand)
    for alias, expr in base_p.items():
        if alias in cand_p and cand_p[alias] != expr:
            items.append(f"列口径被改写：{alias}（{expr} → {cand_p[alias]}）")

    base_tables = {t.sql(dialect=dialect) for t in base.find_all(exp.Table)}
    cand_tables = {t.sql(dialect=dialect) for t in cand.find_all(exp.Table)}
    for t in sorted(base_tables ^ cand_tables):
        items.append(f"底表/连接变化：{t}")

    for f in sorted(where_fingerprints(baseline_sql, dialect) ^ where_fingerprints(candidate_sql, dialect)):
        items.append(f"过滤条件变化：{f}")

    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True, help="基线 SQL 文件（原脚本）")
    ap.add_argument("--candidate", required=True, help="改后 SQL 文件")
    ap.add_argument("--dialect", default="hive", help="SQL 方言，默认 hive")
    ap.add_argument("--max-changes", type=int, default=0, help="允许的最大变更项数，0 表示不限制")
    args = ap.parse_args()

    with open(args.baseline, encoding="utf-8") as f:
        base_sql = f.read()
    with open(args.candidate, encoding="utf-8") as f:
        cand_sql = f.read()

    result = check(base_sql, cand_sql, args.dialect)
    changes = change_items(base_sql, cand_sql, args.dialect)

    print(f"[列] baseline={len(result['baseline_columns'])} candidate={len(result['candidate_columns'])}")
    print(f"[追加列] {result['appended_columns'] or '无'}")
    print(f"[删除列] {result['removed_columns'] or '无'}")
    print(f"[丢失过滤] {result['lost_filters'] or '无'}")
    print(f"[变更项 {len(changes)}]")
    for c in changes:
        print(f"  - {c}")

    ok = result["pass"]
    if args.max_changes and len(changes) > args.max_changes:
        ok = False
        print(f"[FAIL] 变更项 {len(changes)} 超过阈值 {args.max_changes}，不是最小修改")

    for v in result["violations"]:
        print(f"[FAIL] {v}")

    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
