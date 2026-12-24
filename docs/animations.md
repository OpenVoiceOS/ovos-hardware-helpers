# LED animations
<!-- agent-hint
covers: the seven LED animations, their arguments, timing, timeout, one_shot and stop()
source: ovos_hardware_helpers/led/animations.py
generated: no
verify: python3 docs/check_examples.py
see: docs/led-drivers.md, docs/colors.md
-->

This page shows how to run an animation on your [LED driver](led-drivers.md), and how long each one runs.

## Example

`start()` blocks the thread that calls it. Run it in a second thread when your program has other work.

```python
from threading import Thread
from time import sleep

from ovos_color_parser import sRGBAColor
from ovos_hardware_helpers.led.animations import BreatheLedAnimation

# leds is an instance of your AbstractLed driver
animation = BreatheLedAnimation(leds, sRGBAColor(0, 0, 255))
thread = Thread(target=animation.start, daemon=True)
thread.start()
sleep(5)
animation.stop()
thread.join()
```

The dictionary `animations` gives each class by name. The second argument of each class is the main color.

```python
from ovos_color_parser import sRGBAColor
from ovos_hardware_helpers.led.animations import animations

animation = animations["chase"](leds, sRGBAColor(0, 255, 0))
animation.start(one_shot=True)
```

## Start and stop

- `start(timeout=None, one_shot=False)` runs the animation. For `fill`, the default of `one_shot` is `True`.
- `timeout` is a time in seconds. `None` and `0` set no time limit. The animation ends at the first check after that time, so it can run longer.
- `one_shot=True` runs one cycle.
- `stop()` asks the animation to end. The table in [Timing](#timing) shows when the animation reads the request.
- Call `stop()` after `start()` runs. `start()` clears an earlier request.

## Animations

Give each animation an `sRGBAColor`. The animations read its `r`, `g` and `b` fields. `BLACK` is a constant of the same module.

| Name | Class | Arguments after `leds` | What you see | LEDs at the end |
| :--- | :--- | :--- | :--- | :--- |
| `breathe` | `BreatheLedAnimation` | `color` | All LEDs get brighter, then darker | off |
| `chase` | `ChaseLedAnimation` | `foreground_color, background_color=BLACK` | One LED at a time shows the foreground color | off |
| `fill` | `FillLedAnimation` | `fill_color, reverse=False` | The LEDs turn on one by one | on |
| `refill` | `RefillLedAnimation` | `fill_color, reverse=False` | The LEDs turn on one by one, then off in the same order | off |
| `bounce` | `BounceLedAnimation` | `fill_color, reverse=False` | The LEDs turn on one by one, then off in the opposite order | off |
| `blink` | `BlinkLedAnimation` | `color, num_blinks=2, repeat=False` | All LEDs blink | off |
| `alternating` | `AlternatingLedAnimation` | `color` | The even and the odd LEDs light by turns | off |

`reverse=True` starts at the last LED.

## Timing

| Name | Step time | One cycle | With no `timeout` and no `one_shot` | When it reads `stop()` and `timeout` |
| :--- | :--- | :--- | :--- | :--- |
| `breathe` | 0.05 s | 20 steps up and 20 steps down | repeats | after each step |
| `chase` | 0.1 s | one pass, one step for each LED | repeats | after each pass |
| `fill` | 0.05 s | one pass, one step for each LED | runs one pass | never |
| `refill` | 0.05 s | one pass on and one pass off | repeats | after each cycle |
| `bounce` | 0.05 s | one pass on and one pass off | repeats | after each cycle |
| `blink` | 0.25 s on, 0.25 s off | `num_blinks` blinks | runs one cycle | after each cycle |
| `alternating` | 0.5 s | one even step and one odd step | repeats | after each step |

`blink` first turns the LEDs off for 0.25 s. A `stop()` in that time ends the animation before the first blink. With `repeat=True` it repeats, with a pause of 0.5 s between cycles. With `one_shot=True`, it runs one cycle.

`fill` always runs one pass. It writes a warning to the log when you give it a `timeout` or `one_shot=False`. Its `stop()` does nothing.

## Your own animation

Subclass `LedAnimation` and define `start()` and `stop()`. `LedAnimation.__init__(leds)` keeps the driver in `self.leds`.

---
[← Prev](led-drivers.md) · [Home](index.md) · [Next →](colors.md)
