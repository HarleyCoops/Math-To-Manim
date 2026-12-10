"""Extract Math-To-Manim film pipelines for the film-pipelines projection.

The runner executes this file with the ``projections`` module on
``PYTHONPATH``. The module is not a project dependency. ``extract_sources``
is pure and is what the tests call: it reads only the path-to-text mapping
it is given, parses with ``ast``, and returns entities and relationships.

It does not import this repository, start a process, read the clock, or use
the network.
"""

from __future__ import annotations

import ast
import sys
from collections.abc import Mapping
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10, where tomli is a dev dependency.
    import tomli as tomllib


_STAGE_TABLES = ("AGENT_STAGES", "STAGES")
_FILE_RANK = {
    "stages.py": 0,
    "agents.py": 1,
    "models.py": 2,
    "machine.py": 3,
}


def extract_sources(files: Mapping[str, str]) -> dict:
    """Return ``{"entities", "relationships"}`` for one revision's files."""
    if "pyproject.toml" not in files:
        return {"entities": [], "relationships": []}
    scripts = _scripts(files["pyproject.toml"])
    packages = _packages(files)
    names = sorted(set(scripts) & set(packages))
    entities: list[dict] = []
    relationships: list[dict] = []
    for package in names:
        piece = _package(package, packages[package], scripts.get(package, []))
        entities.extend(piece["entities"])
        relationships.extend(piece["relationships"])
    return {"entities": entities, "relationships": relationships}


def _scripts(text: str) -> dict[str, list[str]]:
    project = tomllib.loads(text).get("project", {})
    scripts = project.get("scripts") or {}
    by_package: dict[str, list[str]] = {}
    for command, target in scripts.items():
        if not isinstance(target, str) or ":" not in target:
            continue
        package = target.split(":", 1)[0].split(".", 1)[0]
        by_package.setdefault(package, []).append(command)
    return by_package


def _packages(files: Mapping[str, str]) -> dict[str, dict[str, str]]:
    grouped: dict[str, dict[str, str]] = {}
    for path, text in files.items():
        parts = path.split("/")
        if len(parts) >= 3 and parts[0] == "src" and path.endswith(".py"):
            grouped.setdefault(parts[1], {})[path] = text
    return grouped


def _package(package: str, sources: Mapping[str, str], commands: list[str]) -> dict:
    tables: list[tuple[tuple[int, str], dict]] = []
    review_modes: list[str] = []
    review_evidence: list[dict] = []
    defaults: list[tuple[str, dict]] = []
    gates: dict[str, dict] = {}
    inferred: dict[str, dict] = {}
    for path in sorted(sources):
        module = _parse(path, sources[path])
        found = _module_facts(module, path)
        if found["table"] is not None:
            tables.append((_rank(path), found["table"]))
        if found["review_modes"]:
            review_modes = found["review_modes"]
            review_evidence = found["review_evidence"]
        defaults.extend(found["defaults"])
        for gate_id, gate in found["gates"].items():
            gates.setdefault(gate_id, {"names": [], "evidence": []})
            for name in gate["names"]:
                if name not in gates[gate_id]["names"]:
                    gates[gate_id]["names"].append(name)
            gates[gate_id]["evidence"].extend(gate["evidence"])
        for name, evidence in found["inferred"].items():
            inferred.setdefault(name, evidence)
    table = min(tables, default=(None, None))[1] if tables else None
    return _assemble(package, commands, table, review_modes, review_evidence, defaults, gates, inferred)


def _parse(path: str, text: str) -> ast.AST:
    try:
        return ast.parse(text, filename=path)
    except SyntaxError as exc:
        print(f"film-pipelines: {path} does not parse: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


def _rank(path: str) -> tuple[int, str]:
    return (_FILE_RANK.get(path.rsplit("/", 1)[-1], 9), path)


def _module_facts(module: ast.AST, path: str) -> dict:
    stage_names: list[str] = []
    table = None
    review_modes: list[str] = []
    review_evidence: list[dict] = []
    for statement in module.body if isinstance(module, ast.Module) else []:
        name, value, node = _assignment(statement)
        if name in _STAGE_TABLES and value is not None:
            parsed = _stage_table(value, path, node)
            if parsed is not None:
                table = parsed
                stage_names = [stage["name"] for stage in parsed["stages"]]
        elif name == "CHECKPOINTS" and value is not None and table is not None and not table["dependencies"]:
            extended = _checkpoints(value, stage_names)
            if extended:
                known = {stage["name"]: stage for stage in table["stages"]}
                table = {
                    "dependencies": False,
                    "stages": [
                        known.get(item) or _bare_stage(item, path, value)
                        for item in extended
                    ],
                    "evidence": _evidence(path, node),
                }
        elif name == "REVIEW_MODES" and value is not None:
            modes = _strings(value)
            if modes:
                review_modes = modes
                review_evidence = [_evidence(path, node)]
    return {
        "table": table,
        "review_modes": review_modes,
        "review_evidence": review_evidence,
        "defaults": _defaults(module, path),
        "gates": _gates(module, path),
        "inferred": {} if table is not None else _inferred_stages(module, path),
    }


def _assignment(statement: ast.stmt) -> tuple[str | None, ast.AST | None, ast.AST]:
    if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
        return statement.targets[0].id, statement.value, statement
    if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name) and statement.value is not None:
        return statement.target.id, statement.value, statement
    return None, None, statement


def _stage_table(value: ast.AST, path: str, node: ast.AST) -> dict | None:
    if not isinstance(value, (ast.Tuple, ast.List)) or not value.elts:
        return None
    if all(isinstance(elt, ast.Constant) and isinstance(elt.value, str) for elt in value.elts):
        return {
            "dependencies": False,
            "stages": [_bare_stage(elt.value, path, elt) for elt in value.elts],
            "evidence": _evidence(path, node),
        }
    if not all(isinstance(elt, ast.Call) for elt in value.elts):
        return None
    stages = []
    dependencies = False
    for elt in value.elts:
        stage = _stage_call(elt, path)
        if stage is None:
            return None
        dependencies = dependencies or stage["dependencies"] is not None
        stages.append(stage)
    return {"dependencies": dependencies, "stages": stages, "evidence": _evidence(path, node)}


def _bare_stage(name: str, path: str, node: ast.AST) -> dict:
    return {
        "name": name,
        "artifact": None,
        "dependencies": None,
        "evidence": _evidence(path, node),
    }


def _stage_call(call: ast.Call, path: str) -> dict | None:
    name = _string(call.args[0]) if call.args else None
    artifact = None
    if len(call.args) >= 3:
        artifact = _string(call.args[2])
    dependencies = None
    for keyword in call.keywords:
        if keyword.arg in {"name", "slug"}:
            name = _string(keyword.value) or name
        elif keyword.arg == "artifact":
            artifact = _string(keyword.value) or artifact
        elif keyword.arg == "artifacts":
            first = _first_string(keyword.value)
            if first:
                artifact = first
        elif keyword.arg == "dependencies":
            dependencies = _strings(keyword.value) or []
    if not name:
        return None
    return {
        "name": name,
        "artifact": artifact,
        "dependencies": dependencies,
        "evidence": _evidence(path, call),
    }


def _checkpoints(value: ast.AST, stage_names: list[str]) -> list[str] | None:
    direct = _strings(value)
    if direct:
        return direct
    if (
        isinstance(value, ast.BinOp)
        and isinstance(value.op, ast.Add)
        and isinstance(value.left, ast.Name)
        and value.left.id == "STAGES"
    ):
        extra = _strings(value.right)
        if extra:
            return [*stage_names, *extra]
    return None


def _defaults(module: ast.AST, path: str) -> list[tuple[str, dict]]:
    found: list[tuple[str, dict]] = []
    for node in ast.walk(module):
        if (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "review_mode"
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            found.append((node.value.value, _evidence(path, node)))
        if isinstance(node, ast.Call) and _call_name(node.func) == "add_argument":
            flag = _string(node.args[0]) if node.args else None
            if flag != "--review-mode":
                continue
            for keyword in node.keywords:
                if keyword.arg == "default":
                    mode = _string(keyword.value)
                    if mode:
                        found.append((mode, _evidence(path, keyword)))
    return found


def _gates(module: ast.AST, path: str) -> dict[str, dict]:
    gates: dict[str, dict] = {}
    for node in ast.walk(module):
        if isinstance(node, ast.ExceptHandler) and _returns(node.body, 3):
            names = _exception_names(node.type)
            if names:
                _add_gate(gates, "cli-exit-3", names, _evidence(path, node))
        if isinstance(node, ast.If) and _assigns_stopped(node.body):
            names = _isinstance_names(node.test)
            if names:
                _add_gate(gates, "harness-stop", names, _evidence(path, node))
    return gates


def _add_gate(gates: dict[str, dict], gate_id: str, names: list[str], evidence: dict) -> None:
    gate = gates.setdefault(gate_id, {"names": [], "evidence": []})
    for name in names:
        if name not in gate["names"]:
            gate["names"].append(name)
    gate["evidence"].append(evidence)


def _inferred_stages(module: ast.AST, path: str) -> dict[str, dict]:
    found: dict[str, dict] = {}
    for node in ast.walk(module):
        value = None
        target = None
        if isinstance(node, ast.Assign):
            value = node.value
            target = node.targets[0] if len(node.targets) == 1 else None
        elif isinstance(node, ast.AnnAssign):
            value = node.value
            target = node.target
        if (
            isinstance(target, ast.Attribute)
            and target.attr == "stage"
            and isinstance(value, ast.Constant)
            and isinstance(value.value, str)
        ):
            found.setdefault(value.value, _evidence(path, node))
    return found


def _isinstance_names(test: ast.AST) -> list[str] | None:
    if not isinstance(test, ast.Call) or _call_name(test.func) != "isinstance" or len(test.args) != 2:
        return None
    return _exception_names(test.args[1])


def _exception_names(node: ast.AST | None) -> list[str] | None:
    if isinstance(node, ast.Name):
        return [node.id]
    if isinstance(node, ast.Attribute):
        return [node.attr]
    if isinstance(node, (ast.Tuple, ast.List)):
        names = []
        for elt in node.elts:
            if isinstance(elt, ast.Name):
                names.append(elt.id)
            elif isinstance(elt, ast.Attribute):
                names.append(elt.attr)
            else:
                return None
        return names or None
    return None


def _assigns_stopped(body: list[ast.stmt]) -> bool:
    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        for target in targets:
            if (
                isinstance(target, ast.Subscript)
                and isinstance(target.slice, ast.Constant)
                and target.slice.value == "stopped"
            ):
                return True
    return False


def _returns(body: list[ast.stmt], code: int) -> bool:
    for statement in body:
        if isinstance(statement, ast.Return) and isinstance(statement.value, ast.Constant) and statement.value.value == code:
            return True
        if isinstance(statement, ast.If) and (_returns(statement.body, code) or _returns(statement.orelse, code)):
            return True
    return False


def _assemble(package, commands, table, review_modes, review_evidence, defaults, gates, inferred) -> dict:
    entities = []
    relationships = []
    pipeline_id = f"pipeline:{package}"
    entities.append({
        "id": pipeline_id,
        "kind": "pipeline",
        "label": package.capitalize(),
        "data": {"name": package, "command": _primary_command(package, commands)},
        "evidence": [_evidence("pyproject.toml", None)],
    })
    if table is not None:
        _declared_stages(package, pipeline_id, table, entities, relationships)
    else:
        for name in sorted(inferred):
            stage_id = f"stage:{package}:{name}"
            entities.append({
                "id": stage_id,
                "kind": "stage",
                "label": name,
                "data": {"name": name, "pipeline": package, "confidence": "inferred"},
                "evidence": [inferred[name]],
            })
            relationships.append(_link("enters", pipeline_id, stage_id, package, inferred[name]))
    default_modes = {mode for mode, _evidence_item in defaults}
    conflict = len(default_modes) > 1
    for mode in review_modes:
        mode_id = f"review-mode:{package}:{mode}"
        data = {"name": mode, "pipeline": package}
        if mode in default_modes:
            data["default"] = True
            if conflict:
                data["conflict"] = True
        evidence = list(review_evidence)
        evidence.extend(item for default, item in defaults if default == mode)
        entities.append({
            "id": mode_id,
            "kind": "review-mode",
            "label": mode,
            "data": data,
            "evidence": evidence,
        })
        relationships.append(_link("offers", pipeline_id, mode_id, package, evidence[0] if evidence else None))
    for gate_id, gate in sorted(gates.items()):
        signature = ",".join(sorted(gate["names"]))
        gate_entity = f"gate:{package}:{gate_id}"
        data = {"name": gate_id, "pipeline": package, "signature": signature}
        if gate_id == "cli-exit-3":
            data["exitCode"] = 3
        entities.append({
            "id": gate_entity,
            "kind": "gate",
            "label": "CLI exit 3" if gate_id == "cli-exit-3" else "Harness stop record",
            "data": data,
            "evidence": gate["evidence"],
        })
        relationships.append(_link("guards", pipeline_id, gate_entity, package, gate["evidence"][0]))
        for name in sorted(gate["names"]):
            exception_id = f"exception:{package}:{name}"
            if not any(entity["id"] == exception_id for entity in entities):
                entities.append({
                    "id": exception_id,
                    "kind": "exception",
                    "label": name,
                    "data": {"name": name, "pipeline": package},
                    "evidence": gate["evidence"],
                })
            relationships.append(_link("includes", gate_entity, exception_id, package, gate["evidence"][0]))
    return {"entities": entities, "relationships": relationships}


def _declared_stages(package, pipeline_id, table, entities, relationships) -> None:
    ids = []
    for stage in table["stages"]:
        stage_id = f"stage:{package}:{stage['name']}"
        ids.append(stage_id)
        data = {"name": stage["name"], "pipeline": package}
        if stage.get("artifact"):
            data["artifact"] = stage["artifact"]
        entities.append({
            "id": stage_id,
            "kind": "stage",
            "label": stage["name"],
            "data": data,
            "evidence": [stage["evidence"]],
        })
    if table["dependencies"]:
        incoming = {stage_id: 0 for stage_id in ids}
        by_name = {stage["name"]: stage_id for stage, stage_id in zip(table["stages"], ids)}
        for stage, stage_id in zip(table["stages"], ids):
            for dependency in stage["dependencies"] or []:
                source = by_name.get(dependency)
                if source is None:
                    continue
                incoming[stage_id] += 1
                relationships.append(_link("then", source, stage_id, package, stage["evidence"]))
        for stage_id, count in incoming.items():
            if count == 0:
                relationships.append(_link("starts", pipeline_id, stage_id, package, table["evidence"]))
    else:
        if ids:
            relationships.append(_link("starts", pipeline_id, ids[0], package, table["evidence"]))
        for source, target in zip(ids, ids[1:]):
            relationships.append(_link("then", source, target, package, table["evidence"]))


def _primary_command(package: str, commands: list[str]) -> str:
    preferred = [f"math-to-manim-{package}", f"m2m-{package}"]
    if package == "astra":
        preferred = ["math-to-manim", "m2m", *preferred]
    for command in preferred:
        if command in commands:
            return command
    return sorted(commands)[0] if commands else package


def _link(kind: str, source: str, target: str, package: str, evidence: dict | None) -> dict:
    relationship = {
        "id": f"{kind}:{source}->{target}",
        "kind": kind,
        "from": source,
        "to": target,
        "data": {"pipeline": package},
    }
    if evidence is not None:
        relationship["evidence"] = [evidence]
    return relationship


def _first_string(node: ast.AST) -> str | None:
    if not isinstance(node, (ast.Tuple, ast.List)):
        return _string(node)
    for elt in node.elts:
        value = _string(elt)
        if value is not None:
            return value
    return None


def _strings(node: ast.AST) -> list[str] | None:
    if not isinstance(node, (ast.Tuple, ast.List)):
        return None
    values = []
    for elt in node.elts:
        value = _string(elt)
        if value is None:
            return None
        values.append(value)
    return values


def _string(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _evidence(path: str, node: ast.AST | None) -> dict:
    evidence = {"kind": "file", "source": path}
    if node is not None and getattr(node, "lineno", None):
        evidence["location"] = {"line": node.lineno, "column": (node.col_offset or 0) + 1}
    return evidence


def main() -> None:
    """Entry the Projections runner invokes.

    ``projections`` is injected by the runner and is absent when tests import
    the parser, so the import stays beside this call.
    """
    from projections import request, result

    if not request.subject_exists("pyproject.toml"):
        result(schema="graph/v0", entities=[], relationships=[])
        return
    root = Path(request.root)
    files = {}
    for path in request.files():
        if path == "pyproject.toml" or (path.startswith("src/") and path.endswith(".py")):
            files[path] = (root / path).read_text(encoding="utf-8")
    extracted = extract_sources(files)
    result(schema="graph/v0", entities=extracted["entities"], relationships=extracted["relationships"])


if __name__ == "__main__":
    main()
