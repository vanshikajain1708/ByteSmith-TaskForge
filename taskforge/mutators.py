"""Source-level mutation operators (bug injection) using the AST for precise locations.

Each operator rewrites ONE small expression in ONE line, so the resulting bug is a
realistic one-line regression and the diff stays minimal.
"""
import ast
from dataclasses import dataclass

CMP = {ast.Eq: "!=", ast.NotEq: "==", ast.Lt: ">=", ast.LtE: ">", ast.Gt: "<=",
       ast.GtE: "<", ast.In: "not in", ast.NotIn: "in", ast.Is: "is not", ast.IsNot: "is"}
CMP_TXT = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">",
           ast.GtE: ">=", ast.In: "in", ast.NotIn: "not in", ast.Is: "is", ast.IsNot: "is not"}


@dataclass
class Mutation:
    file: str
    line: int
    operator: str
    original_line: str
    mutated_line: str


def _splice(line: str, start: int, end: int, new: str) -> str:
    b = line.encode("utf-8")
    return (b[:start] + new.encode("utf-8") + b[end:]).decode("utf-8")


def _between(line: str, start: int, end: int) -> str:
    return line.encode("utf-8")[start:end].decode("utf-8")


def find_mutations(rel_file: str, source: str):
    """Yield Mutation objects for every applicable site in `source`."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return
    lines = source.splitlines()
    for node in ast.walk(tree):
        if not hasattr(node, "lineno"):
            continue
        ln = node.lineno
        if getattr(node, "end_lineno", ln) != ln:
            continue
        line = lines[ln - 1]

        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left, right, op = node.left, node.comparators[0], node.ops[0]
            if left.end_lineno == ln and right.lineno == ln and type(op) in CMP:
                mid = _between(line, left.end_col_offset, right.col_offset)
                if mid.strip() == CMP_TXT[type(op)]:
                    new = _splice(line, left.end_col_offset, right.col_offset, f" {CMP[type(op)]} ")
                    yield Mutation(rel_file, ln, "comparison_flip", line, new)

        elif isinstance(node, ast.BoolOp) and len(node.values) == 2:
            a, b = node.values
            if a.end_lineno == ln and b.lineno == ln:
                mid = _between(line, a.end_col_offset, b.col_offset).strip()
                want = "and" if isinstance(node.op, ast.And) else "or"
                if mid == want:
                    flip = "or" if want == "and" else "and"
                    new = _splice(line, a.end_col_offset, b.col_offset, f" {flip} ")
                    yield Mutation(rel_file, ln, "boolean_operator_swap", line, new)

        elif isinstance(node, ast.Return) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, bool):
            v = node.value
            new = _splice(line, v.col_offset, v.end_col_offset, str(not v.value))
            yield Mutation(rel_file, ln, "return_bool_flip", line, new)

        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)) \
                and isinstance(node.right, ast.Constant) and isinstance(node.right.value, int) \
                and not isinstance(node.right.value, bool):
            l, r = node.left, node.right
            if l.end_lineno == ln and r.lineno == ln:
                mid = _between(line, l.end_col_offset, r.col_offset).strip()
                want = "+" if isinstance(node.op, ast.Add) else "-"
                if mid == want:
                    flip = "-" if want == "+" else "+"
                    new = _splice(line, l.end_col_offset, r.col_offset, f" {flip} ")
                    yield Mutation(rel_file, ln, "off_by_one", line, new)


def apply_mutation(source: str, m: Mutation) -> str:
    lines = source.splitlines(keepends=True)
    ending = "\n" if lines[m.line - 1].endswith("\n") else ""
    lines[m.line - 1] = m.mutated_line + ending
    return "".join(lines)
