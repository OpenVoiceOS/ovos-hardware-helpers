# Colors
<!-- agent-hint
covers: what eval_color() returns for each input type
source: ovos_hardware_helpers/led/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/animations.md
-->

This page shows how a driver or plugin turns a color from a user or a configuration file into a color object, with `eval_color()`.

## Example

`eval_color()` can return `None`, so give a default.

```python
from ovos_color_parser import sRGBAColor
from ovos_hardware_helpers.led import eval_color

value = "#00A8FF"  # the color that the user gave
color = eval_color(value)
if color is None:
    color = sRGBAColor(0, 0, 255)
```

## Results

| Input | Result |
| :--- | :--- |
| A color object of `ovos-color-parser`, such as `sRGBAColor`, `HSVColor` or `HLSColor` | The same object |
| A string of 3 or 6 hexadecimal digits, with or without `#` | An `sRGBAColor` with those values |
| A different string | The result of `color_from_description()` with `fuzzy=False`. It is `None` when the text holds no known color name or object name |
| A tuple of 3 or 4 items | `None` |
| Any other value | The result for the name `"Mycroft blue"`, with a warning in the log |

For a tuple, make the color yourself with `sRGBAColor(*value)`. A value outside 0 to 255 raises `ValueError`.

`eval_color()` has no language argument, so it matches English names. It also does not match by similarity, so it does not find a misspelled name. For a name in a different language, or a match by similarity, call `color_from_description()` of `ovos-color-parser`. Its arguments `lang` and `fuzzy` control this.

The animations need the fields `r`, `g` and `b`. An `HSVColor` or an `HLSColor` does not have them, so pass its `as_rgb` value to an animation.

The base classes and the animations do not call `eval_color()`. Call it in your own code.

---
[← Prev](animations.md) · [Home](index.md) · [Next →](fan-and-switches.md)
