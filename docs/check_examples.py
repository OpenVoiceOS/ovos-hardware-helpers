#!/usr/bin/env python3
"""Compare the documentation tables and examples with the source, as text and AST."""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PKG = ROOT / "ovos_hardware_helpers"
MODULES = {
    "ovos_hardware_helpers.led": PKG / "led" / "__init__.py",
    "ovos_hardware_helpers.led.animations": PKG / "led" / "animations.py",
    "ovos_hardware_helpers.fan": PKG / "fan.py",
    "ovos_hardware_helpers.switches": PKG / "switches.py",
}
errors = []


def tree(module):
    return ast.parse(MODULES[module].read_text())


def classes(module):
    return {n.name: n for n in tree(module).body if isinstance(n, ast.ClassDef)}


def arguments(func, skip):
    args = func.args.args
    defaults = [None] * (len(args) - len(func.args.defaults)) + func.args.defaults
    return ", ".join(a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
                     for a, d in list(zip(args, defaults))[skip:])


def decorators(func):
    return {ast.unparse(d) for d in func.decorator_list}


def members(cls):
    out = {}
    for f in (n for n in cls.body if isinstance(n, ast.FunctionDef)):
        if f.name.startswith("_"):
            continue
        if "property" in decorators(f):
            out[f.name] = f.name
        else:
            skip = 0 if "staticmethod" in decorators(f) else 1
            out[f.name] = f"{f.name}({arguments(f, skip)})"
    return out


def table(page, first_header, heading=None):
    """Rows of the table whose first header cell is ``first_header``."""
    text = (DOCS / page).read_text()
    if heading:
        text = text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
    rows, inside = [], False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == first_header:
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not cells[0].startswith(":"):
            rows.append(cells)
    return rows


def names(cell):
    return re.findall(r"`([^`]+)`", cell)


def compare(label, documented, source):
    print(f"compared {label}: {len(source)} item(s)")
    if documented != source:
        errors.append(f"{label}\n  docs:   {documented}\n  source: {source}")


# Base class member tables
for page, heading, module, name in (
        ("led-drivers.md", "Members", "ovos_hardware_helpers.led", "AbstractLed"),
        ("fan-and-switches.md", "Fan", "ovos_hardware_helpers.fan", "AbstractFan"),
        ("fan-and-switches.md", "Switches", "ovos_hardware_helpers.switches", "AbstractSwitches")):
    documented = sorted(names(row[0])[0] for row in table(page, "Member", heading))
    compare(f"{name} members", documented, sorted(members(classes(module)[name]).values()))

# Animation registry and arguments
anim = classes("ovos_hardware_helpers.led.animations")
registry = next(n.value for n in tree("ovos_hardware_helpers.led.animations").body
                if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "animations")
registry = {k.value: v.id for k, v in zip(registry.keys, registry.values)}


def method(cls, name):
    return next(f for f in anim[cls].body if isinstance(f, ast.FunctionDef) and f.name == name)


documented = {names(r[0])[0]: (names(r[1])[0], names(r[2])[0])
              for r in table("animations.md", "Name", "Animations")}
source = {key: (cls, arguments(method(cls, "__init__"), 2)) for key, cls in registry.items()}
compare("animation classes and arguments", documented, source)

# start() defaults: the general signature on the page, then its exceptions
page = (DOCS / "animations.md").read_text()
general = re.findall(r"`start\(timeout=None, one_shot=(\w+)\)`", page)
stated = dict(re.findall(r"For `(\w+)`, the default of `one_shot` is `(\w+)`", page))
documented = {key: [stated[key]] if key in stated else general for key in registry}
source = {key: [arguments(method(cls, "start"), 1).split("one_shot=")[1]]
          for key, cls in registry.items()}
compare("start() one_shot defaults", documented, source)

# get_cpu_temp() value of the base class
documented = set(re.findall(r"`(-\d+\.\d+)`", (DOCS / "fan-and-switches.md").read_text()))
cpu_temp = next(f for f in classes("ovos_hardware_helpers.fan")["AbstractFan"].body
                if isinstance(f, ast.FunctionDef) and f.name == "get_cpu_temp")
compare("AbstractFan.get_cpu_temp() value", documented,
        {ast.unparse(n.value) for n in ast.walk(cpu_temp) if isinstance(n, ast.Return)})


def used_classes(cls):
    """The class and each animation class that it builds."""
    built = {n.func.id for n in ast.walk(anim[cls])
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in anim}
    return [cls, *built]


def delays(cls):
    found = set()
    for name in used_classes(cls):
        for n in ast.walk(anim[name]):
            if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) in ("self.step_delay", "self.delay"):
                found.add(n.value.value)
            elif (isinstance(n, ast.Call) and ast.unparse(n.func) == "self._delay.wait"
                  and isinstance(n.args[0], ast.Constant)):
                found.add(n.args[0].value)
    return found


documented = {names(r[0])[0]: {float(v) for v in re.findall(r"([\d.]+) s\b", r[1])}
              for r in table("animations.md", "Name", "Timing")}
source = {key: delays(cls) for key, cls in registry.items()}
# the 0.5 s pause of blink is in the text below the table
pause = "pause of 0.5 s" in (DOCS / "animations.md").read_text()
documented["blink"] = documented.get("blink", set()) | ({0.5} if pause else set())
compare("animation step times", documented, source)


def led_calls(cls):
    found = set()
    for name in used_classes(cls):
        for n in ast.walk(anim[name]):
            if isinstance(n, ast.Attribute) and ast.unparse(n.value) in ("leds", "self.leds"):
                found.add(n.attr)
    return found


led_members = members(classes("ovos_hardware_helpers.led")["AbstractLed"])
documented = {names(r[0])[0].split("(")[0]: set(names(r[2]))
              for r in table("led-drivers.md", "Member", "Members")}
source = {m: {key for key, cls in registry.items() if m in led_calls(cls)} for m in led_members}
compare("animations that call each AbstractLed member", documented, source)

# eval_color fallback name and tuple length
eval_color = next(n for n in tree("ovos_hardware_helpers.led").body
                  if isinstance(n, ast.FunctionDef) and n.name == "eval_color")
colors = (DOCS / "colors.md").read_text()
fallback = [n.args[0].value for n in ast.walk(eval_color)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "color_from_description"
            and isinstance(n.args[0], ast.Constant)]
compare("eval_color fallback name", re.findall(r'the name `"([^"]+)"`', colors), fallback)
bounds = [ast.unparse(n) for n in ast.walk(eval_color)
          if isinstance(n, ast.Compare) and "len(color)" in ast.unparse(n)]
compare("eval_color tuple length",
        [f"{a} <= len(color) <= {b}" for a, b in re.findall(r"A tuple of (\d) or (\d) items", colors)], bounds)

# Python examples: they parse, the imports exist and each driver defines each abstract member
blocks = 0
for page in [ROOT / "README.md", *sorted(DOCS.glob("*.md"))]:
    for code in re.findall(r"^```python\n(.*?)^```", page.read_text(), re.M | re.S):
        blocks += 1
        parsed = ast.parse(code)
        bases = {}
        for node in ast.walk(parsed):
            if (isinstance(node, ast.Subscript) and ast.unparse(node.value) == "animations"
                    and isinstance(node.slice, ast.Constant) and node.slice.value not in registry):
                errors.append(f"{page.name}: animations has no {node.slice.value}")
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom) and node.module in MODULES:
                defined = {getattr(n, "name", None) for n in tree(node.module).body}
                defined |= {ast.unparse(n.targets[0]) for n in tree(node.module).body
                            if isinstance(n, ast.Assign)}
                for alias in node.names:
                    if alias.name not in defined:
                        errors.append(f"{page.name}: {node.module} has no {alias.name}")
                    elif alias.name.startswith("Abstract"):
                        bases[alias.name] = classes(node.module)[alias.name]
        for node in parsed.body:
            if isinstance(node, ast.ClassDef):
                for base in (ast.unparse(b) for b in node.bases):
                    wanted = {f.name for f in bases[base].body if isinstance(f, ast.FunctionDef)
                              and "abstractmethod" in decorators(f)}
                    missing = wanted - {f.name for f in node.body if isinstance(f, ast.FunctionDef)}
                    if missing:
                        errors.append(f"{page.name}: {node.name} lacks {sorted(missing)}")
print(f"compared python examples: {blocks} block(s)")

for error in errors:
    print(f"DIFFERENCE {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
