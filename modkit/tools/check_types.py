"""Checks members and overrides of the official mod's AngelScript against the classes they belong to.

    python3 modkit/tools/check_types.py <ModKit>/Script <ModKit gh-pages folder>/script-reference

check_as.py only asks whether a name exists anywhere. This asks whether it exists where it is used:
- "Var.Member": Var declared with a class or struct type (a field, a parameter, a local, a Cast<>), Member must be
  a member of that type or of a parent (the reference's member lists hold the inherited ones). One step further for
  "Var.Prop.Member" when the reference gives Prop's type.
- "Type::Name": Name must be a member of Type (static functions, Get() of subsystems) or of the namespace Type.
- "Super::Name" and methods marked override or BlueprintOverride: Name must be a member of the parent class.
- Our own classes are read from modkit/G1R_MegaMod/Script (fields, methods, parent); the game's mixin functions
  ("mixin bool HasGameplayTag(const AGothicCharacterState CharacterState, ...)") count as members of their first
  parameter's type and its children. Script names: a bool "bX" can be used as "X", a function "GetX()" as "X".
- Out parameters ("float32 &Out"): a plain variable passed there must be declared with that type (int = int32; float
  is not float32: the game's scripts pass float32 variables to float32 out parameters).
Not checked: other parameter types and counts, expressions whose type needs more than a declaration (calls, indexing).
The game's compiler reports those (-as-development-mode). Exit status 1 when a member is not found.
"""
import glob
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OURS = os.path.normpath(os.path.join(HERE, "..", "G1R_MegaMod", "Script"))
TYPE = r"(?:const\s+)?([UAFE][A-Za-z0-9_]+|T[A-Z][A-Za-z]*<[^;(){}]*?>)\s*&?"
FIELD = r"(?:const\s+)?([UAFE][A-Za-z0-9_]+|T[A-Z][A-Za-z]*<[^;(){}]*?>|float|float32|float64|double|int|int32|int64|bool|uint8)\s*&?"
# members every UObject / struct has in script without the reference listing them
ALWAYS = {"StaticClass", "DefaultObject", "GetDefaultObject", "IsA", "GetName", "Get", "ToString", "IsValid",
          "GetWorld", "GetOuter", "opEquals", "Class"}
CONTAINER = {"Num", "Add", "AddUnique", "Remove", "RemoveAt", "Contains", "Find", "FindOrAdd", "Empty", "Reset",
             "IsEmpty", "Last", "Insert", "Sort", "IsValidIndex", "Get", "IsValid", "Value", "Key", "Len",
             "ToString", "IsNone", "Append", "SetNum", "FindIndex", "GetKeys", "GetValues"}
FSTRING = {"Len", "IsEmpty", "Contains", "StartsWith", "EndsWith", "ToUpper", "ToLower", "Replace", "Split",
           "Left", "Right", "Mid", "Find", "TrimStartAndEnd", "IsNumeric", "ToString", "ParseIntoArray"}


def strip(text):
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return re.sub(r'(?:[nf]?)"(?:[^"\\\n]|\\.)*"', '""', text)


SIGS = {}  # (type, function) -> [{position: out parameter type}]
FULL = {}  # our class -> {field: declared type}


def norm(kind):
    kind = re.sub(r"\s+", "", kind.replace("const ", "")).replace("&", "")
    return {"int32": "int", "float64": "double"}.get(kind, kind)


def outs(params):
    """{position: type} of the out parameters (non-const references) in a parameter list."""
    found, depth, part, parts = {}, 0, "", []
    for ch in params:
        depth += ch == "<"
        depth -= ch == ">"
        if ch == "," and depth == 0:
            parts.append(part)
            part = ""
        else:
            part += ch
    parts.append(part)
    for i, p in enumerate(parts):
        p = p.split("=")[0].strip()
        if "&" in p and not p.startswith("const ") and "&in" not in p:
            found[i] = norm(re.sub(r"&\s*(out\s+)?[A-Za-z_][A-Za-z0-9_]*$", "", p).strip())
    return found


def cell(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).replace("\xa0", " ").strip()


def read_reference(folder):
    """{type name: {member: member type or ''}} and {type name: ancestors} from the class, struct and namespace
    pages (a class page lists the inherited members too, under "... inherited from <parent>")."""
    known, ancestors = {}, {}
    for path in glob.glob(os.path.join(folder, "*.html")):
        base = os.path.basename(path)
        if not base.startswith(("class_", "struct_", "namespace")) or base.endswith("-members.html"):
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        m = re.search(r"<title>[^:<]*:\s*([A-Za-z0-9_:]+)\s+(?:Class|Struct|Namespace)\s+Reference", text)
        if not m:
            continue
        members = known.setdefault(m.group(1), {})
        ancestors[m.group(1)] = set(re.findall(r"inherited from (?:<a [^>]*>)?([A-Za-z0-9_]+)", text))
        for left, right in re.findall(r'<tr class="memitem:[^"]*"[^>]*><td class="memItemLeft"[^>]*>(.*?)</td>'
                                      r'<td class="memItemRight"[^>]*>(.*?)</td>', text, re.S):
            right = cell(right)
            name = re.match(r"([A-Za-z_][A-Za-z0-9_]*)", right)
            if not name:
                continue
            kind = cell(left).replace("static ", "").replace("const ", "").strip()
            is_call = "(" in right
            if is_call:
                SIGS.setdefault((m.group(1), name.group(1)), []).append(outs(right[right.find("(") + 1:right.rfind(")")]))
            members.setdefault(name.group(1), "" if is_call else kind)
    return known, ancestors


def read_mixins(script):
    """{type name: {function names}} of the game's mixin functions."""
    mixins = {}
    for path in glob.glob(os.path.join(script, "**", "*.as"), recursive=True):
        text = strip(open(path, encoding="utf-8", errors="replace").read())
        for m in re.finditer(r"\bmixin\s+[A-Za-z0-9_<>, &]+?\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(\s*(?:const\s+)?"
                             r"([UAF][A-Za-z0-9_]+)", text):
            mixins.setdefault(m.group(2), set()).add(m.group(1))
    return mixins


def split_args(text):
    parts, depth, part = [], 0, ""
    for ch in text:
        if ch in "(<[":
            depth += 1
        elif ch in ")>]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(part)
            part = ""
        else:
            part += ch
    parts.append(part)
    return parts


def matching(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(text)


def bare(kind):
    kind = kind.replace("const ", "").replace("&", "").strip()
    m = re.match(r"(T[A-Za-z]+)<(.*)>$", kind)
    if m and m.group(1) in ("TSubclassOf", "TSoftObjectPtr", "TSoftClassPtr", "TWeakObjectPtr"):
        return m.group(1)
    return m.group(1) if m else kind


def read_ours(files):
    """Our classes: {name: (parent, {member: type})}."""
    ours = {}
    for path in files:
        text = strip(open(path, encoding="utf-8", errors="replace").read())
        for m in re.finditer(r"\b(?:class|struct)\s+([UAF][A-Za-z0-9_]+)\s*(?::\s*([UAF][A-Za-z0-9_]+))?\s*\{", text):
            end = matching(text, m.end() - 1)
            body = text[m.end():end]
            flat = re.sub(r"\{[^{}]*\}", "", body)
            while re.search(r"\{[^{}]*\}", flat):
                flat = re.sub(r"\{[^{}]*\}", "", flat)
            members = {}
            for f in re.finditer(FIELD + r"\s+([A-Za-z_][A-Za-z0-9_]*)\s*(=[^;]*)?;", flat):
                members[f.group(2)] = bare(f.group(1))
                FULL.setdefault(m.group(1), {})[f.group(2)] = f.group(1)
            for f in re.finditer(r"([A-Za-z_][A-Za-z0-9_<>, ]*?)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^()]*)\)", flat):
                members.setdefault(f.group(2), "")
                SIGS.setdefault((m.group(1), f.group(2)), []).append(outs(f.group(3)))
            ours[m.group(1)] = (m.group(2), members)
    return ours


class Checker:
    def __init__(self, known, ancestors, mixins, ours):
        self.known, self.ancestors, self.mixins, self.ours, self.problems = known, ancestors, mixins, ours, []
        self.unknown = set()
        self.full, self.fulltypes = {}, {}

    def lineage(self, kind):
        """The type, its parents (ours and the reference's) as names."""
        names, seen = [], set()
        while kind and kind not in seen:
            seen.add(kind)
            names.append(kind)
            if kind in self.ours:
                kind = self.ours[kind][0]
                continue
            names.extend(self.ancestors.get(kind, ()))
            break
        return names

    def mixin(self, kind, name):
        return any(name in self.mixins.get(k, ()) for k in self.lineage(kind))

    def members(self, kind, seen=None):
        """All members of a type (its parents' too), None when the type is not known at all."""
        seen = seen or set()
        if kind in seen:
            return {}
        seen.add(kind)
        if kind in self.ours:
            parent, own = self.ours[kind]
            result = dict(self.members(parent, seen) or {}) if parent else {}
            result.update(own)
            return result
        return self.known.get(kind)

    def has(self, kind, name):
        if kind in ("FString", "FName", "FText"):
            return name in FSTRING or name in ALWAYS or name in (self.known.get(kind) or {})
        if kind.startswith("T") and kind[1:2].isupper() and kind in ("TArray", "TMap", "TSet", "TSubclassOf",
                                                                       "TSoftObjectPtr", "TSoftClassPtr",
                                                                       "TWeakObjectPtr", "TOptional"):
            return name in CONTAINER or name in ALWAYS
        found = self.members(kind)
        if found is None:
            self.unknown.add(kind)
            return None
        names = (name, "b" + name, "Get" + name, "Set" + name)
        return any(n in found for n in names) or name in ALWAYS or any(self.mixin(kind, n) for n in names)

    def member_type(self, kind, name):
        found = self.members(kind) or {}
        return bare(found.get(name, "")) or None

    def check_outs(self, path, text, start, body, scope, full):
        for cm in re.finditer(r"(?<![\w.:])([A-Za-z_][A-Za-z0-9_]*)\s*(\.|::)\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(", body):
            kind = scope.get(cm.group(1)) if cm.group(2) == "." else cm.group(1)
            if not kind:
                continue
            sigs = []
            for k in self.lineage(kind):
                sigs = SIGS.get((k, cm.group(3)))
                if sigs:
                    break
            if not sigs or not any(sigs):
                continue
            close = cm.end() - 1
            depth = 0
            for i in range(close, len(body)):
                depth += body[i] in "(<[" and body[i] != "<"
                depth -= body[i] in ")]"
                if body[i] == "(" and i != close:
                    pass
                if depth == 0:
                    break
            args = split_args(body[cm.end():i])
            for sig in sigs:
                if len(sig) and max(sig) >= len(args):
                    continue
                for pos, want in sig.items():
                    arg = args[pos].strip()
                    have = full.get(arg)
                    if have and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", arg) and have != want:
                        self.report(path, text, start + cm.start(), "%s%s%s: argument %d (%s) is %s, the out parameter "
                                    "wants %s" % (cm.group(1), cm.group(2), cm.group(3), pos + 1, arg, have, want))
                break

    def report(self, path, text, pos, message):
        line = text.count("\n", 0, pos) + 1
        self.problems.append("%s:%d: %s" % (os.path.relpath(path, OURS), line, message))

    def check_file(self, path):
        raw = open(path, encoding="utf-8").read()
        text = strip(raw)
        for cm in re.finditer(r"\b(?:class|struct)\s+([UAF][A-Za-z0-9_]+)\s*(?::\s*([UAF][A-Za-z0-9_]+))?\s*\{", text):
            name, parent = cm.group(1), cm.group(2)
            end = matching(text, cm.end() - 1)
            fields = dict(self.ours.get(name, (None, {}))[1])
            self.full = {k: norm(v) for k, v in self.fulltypes.get(name, {}).items()}
            for fm in re.finditer(r"(UFUNCTION\(([^)]*)\)\s*)?([A-Za-z_][A-Za-z0-9_<>, &]*?)\s+([A-Za-z_][A-Za-z0-9_]*)"
                                  r"\s*\(([^()]*)\)\s*(const)?\s*(override)?\s*(const)?\s*\{", text[cm.end():end]):
                start = cm.end() + fm.start()
                body_start = cm.end() + fm.end() - 1
                body_end = matching(text, body_start)
                method = fm.group(4)
                if method in ("if", "for", "while", "switch", "return"):
                    continue
                if parent and (fm.group(7) or (fm.group(2) and "BlueprintOverride" in fm.group(2))):
                    if self.has(parent, method) is False:
                        self.report(path, text, start, "%s overrides %s, which %s does not have" % (name, method, parent))
                scope = dict(fields)
                keep = dict(self.full)
                for pm in re.finditer(FIELD + r"\s+([A-Za-z_][A-Za-z0-9_]*)", fm.group(5)):
                    if pm.group(1)[0] in "UAFET":
                        scope[pm.group(2)] = bare(pm.group(1))
                    self.full[pm.group(2)] = norm(pm.group(1))
                self.check_body(path, text, body_start, body_end, scope, parent)
                self.full = keep
        # namespace functions (outside classes)
        for nm in re.finditer(r"\bnamespace\s+[A-Za-z_]+\s*\{", text):
            end = matching(text, nm.end() - 1)
            for fm in re.finditer(r"([A-Za-z_][A-Za-z0-9_<>, &]*?)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^()]*)\)\s*\{",
                                  text[nm.end():end]):
                body_start = nm.end() + fm.end() - 1
                scope, self.full = {}, {}
                for pm in re.finditer(FIELD + r"\s+([A-Za-z_][A-Za-z0-9_]*)", fm.group(3)):
                    if pm.group(1)[0] in "UAFET":
                        scope[pm.group(2)] = bare(pm.group(1))
                    self.full[pm.group(2)] = norm(pm.group(1))
                self.check_body(path, text, body_start, matching(text, body_start), scope, None)

    def check_body(self, path, text, start, end, scope, parent):
        body = text[start:end]
        scope = dict(scope)
        full = dict(self.full)
        for dm in re.finditer(FIELD + r"\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|;|:)", body):
            if dm.group(1)[0] in "UAFET":
                scope[dm.group(2)] = bare(dm.group(1))
            full[dm.group(2)] = norm(dm.group(1))
        self.check_outs(path, text, start, body, scope, full)
        for dm in re.finditer(r"\bauto\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*Cast<([UA][A-Za-z0-9_]+)>", body):
            scope[dm.group(1)] = dm.group(2)
        for am in re.finditer(r"(?<![\w.:])([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*([A-Za-z_][A-Za-z0-9_]*)"
                              r"(?:\s*\.\s*([A-Za-z_][A-Za-z0-9_]*))?", body):
            var, member, more = am.groups()
            kind = scope.get(var)
            if not kind:
                continue
            found = self.has(kind, member)
            if found is False:
                self.report(path, text, start + am.start(), "%s (%s) has no member %s" % (var, kind, member))
                continue
            if more and found:
                inner = self.member_type(kind, member)
                if inner and self.has(inner, more) is False:
                    self.report(path, text, start + am.start(),
                                "%s.%s (%s) has no member %s" % (var, member, inner, more))
        for sm in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)::([A-Za-z_][A-Za-z0-9_]*)", body):
            owner, name = sm.groups()
            if owner == "Super":
                if parent and self.has(parent, name) is False:
                    self.report(path, text, start + sm.start(), "Super::%s: %s has no %s" % (name, parent, name))
                continue
            if not re.match(r"[UA][A-Z]", owner):
                continue
            found = self.has(owner, name)
            if found is False and not (name == "Get" and "Subsystem" in owner):
                self.report(path, text, start + sm.start(), "%s has no %s" % (owner, name))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    known, ancestors = read_reference(sys.argv[2])
    if len(known) < 1000:
        sys.exit("only %d classes read from %s: not the script-reference folder?" % (len(known), sys.argv[2]))
    mixins = read_mixins(sys.argv[1])
    files = sorted(glob.glob(os.path.join(OURS, "**", "*.as"), recursive=True))
    # the game's script classes (not every one is in the reference), then ours
    classes = read_ours(sorted(glob.glob(os.path.join(sys.argv[1], "**", "*.as"), recursive=True)))
    classes = {k: v for k, v in classes.items() if k not in known}
    classes.update(read_ours(files))
    checker = Checker(known, ancestors, mixins, classes)
    checker.fulltypes = FULL
    for path in files:
        checker.check_file(path)
    for p in checker.problems:
        print(p)
    if checker.unknown:
        print("types not known, their members not checked: " + ", ".join(sorted(checker.unknown)))
    print("%d file(s), %d type(s) in the reference, %d problem(s)" % (len(files), len(known), len(checker.problems)))
    return 1 if checker.problems else 0


if __name__ == "__main__":
    sys.exit(main())
