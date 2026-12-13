"""Read-only advisory interface. No execution, workspace, credentials or changes."""
import ast
import builtins
import symtable

from ..a7_execution_environment.workspace import require
from . import campaign
from .languages import PROFILES


def python_findings(source, available_modules=None):
    """Conservative, closed-world checks for direct calls with literal arguments."""
    try:
        tree = ast.parse(source)
        compile(tree, "sample.py", "exec")
        scope = symtable.symtable(source, "sample.py", "exec")
    except (SyntaxError, ValueError) as error:
        return [dict(code=type(error).__name__, line=getattr(error,"lineno",None))]
    found = []
    known = set(dir(builtins)) | {"__name__", "__file__", "__package__"}
    known.update(s.get_name() for s in scope.get_symbols()
                 if s.is_assigned() or s.is_imported() or s.is_namespace())
    pending = [scope]
    while pending:
        table = pending.pop()
        pending.extend(table.get_children())
        for symbol in table.get_symbols():
            if symbol.is_referenced() and symbol.is_global() and symbol.get_name() not in known:
                found.append(dict(code="possible_unknown_global", scope=table.get_name(),
                                  symbol=symbol.get_name(), line=table.get_lineno() or 1))
    functions = {f.name:f for f in tree.body if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))
                 and not f.decorator_list}
    for node in ast.walk(tree):
        if available_modules is not None and isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module]
            for name in names:
                if name and name.split(".")[0] not in available_modules:
                    found.append(dict(code="undeclared_module", line=node.lineno))
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in functions and not node.keywords
                and not any(isinstance(arg,ast.Starred) for arg in node.args)):
            continue
        params = functions[node.func.id].args
        fixed = params.posonlyargs + params.args
        if (len(node.args) < len(fixed)-len(params.defaults)
                or (not params.vararg and len(node.args)>len(fixed))
                or any(v is None for v in params.kw_defaults)):
            found.append(dict(code="possible_arity_mismatch", line=node.lineno))
        for actual, param in zip(node.args, fixed):
            annotation = param.annotation
            if (isinstance(actual, ast.Constant) and isinstance(annotation, ast.Name)
                    and annotation.id in ("str","int","bytes","bool","float")
                    and not isinstance(actual.value, getattr(builtins,annotation.id))
                    and not (annotation.id == "float" and isinstance(actual.value,int))):
                found.append(dict(code="possible_literal_type_mismatch",line=node.lineno))
    return found


def suggest(artifact, approved_sha256, language, sources, allowed_tools=()):
    """An administrator pins a model for this advisory call, independently of a task grant."""
    require(bool(approved_sha256), "independent digest required")
    model = campaign.restore(artifact, approved_sha256)
    c = model.config
    task = c["task"]
    require(language in c["languages"], "unsupported language")
    value, confidence = model.predict(language, sources, c["threshold"], c["max_tokens"])
    if task == "tool" and (value not in allowed_tools or value != PROFILES[language][1]):
        value = None
    return dict(schema="A7_OPERATOR_ADVICE_V1", task=task, model_sha256=approved_sha256,
                suggestion=value, confidence=confidence, decision_required=not value,
                execution_authorized=False, publication_authorized=False)
