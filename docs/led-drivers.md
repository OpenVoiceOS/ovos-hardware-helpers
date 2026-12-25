# LED drivers
<!-- agent-hint
covers: how to subclass AbstractLed and which members the animations call
source: ovos_hardware_helpers/led/__init__.py, ovos_hardware_helpers/led/animations.py
generated: no
verify: python3 docs/check_examples.py
see: docs/animations.md, docs/colors.md
-->

This page shows how to write an LED driver on `AbstractLed`, and what the animations expect from it.

## Example

This driver keeps the LED values in a list. `write` is your code that sends the list to the hardware.

```python
from ovos_hardware_helpers.led import AbstractLed


class BufferedLed(AbstractLed):
    def __init__(self, write, count):
        self._write = write
        self._state = [(0, 0, 0)] * count

    @property
    def num_leds(self):
        return len(self._state)

    @property
    def capabilities(self):
        return {"num_leds": self.num_leds}

    def set_led(self, led_idx, color, immediate=True):
        self._state[led_idx] = color
        if immediate:
            self.show()

    def fill(self, color):
        self._state = [color] * self.num_leds
        self.show()

    def show(self):
        self._write(self._state)

    def shutdown(self):
        self.fill((0, 0, 0))
```

## Rules for a driver

- A color is a tuple `(r, g, b)` of integers from 0 to 255.
- `fill()` must change the hardware itself. The animations do not call `show()` after `fill()`.
- `set_led()` with `immediate=True` must change the hardware. With `immediate=False`, it keeps the value until `show()`.
- Define the first six members of the table below. The base class does not inherit from `abc.ABC`, so Python makes an instance of a class that lacks one of them. That method or property then returns `None`.

## Members

The names in the last column are the keys of the [animation registry](animations.md#animations).

| Member | What it does | Animations that call it |
| :--- | :--- | :--- |
| `num_leds` | Property. The number of LEDs that the driver can set | `chase`, `fill`, `refill`, `bounce`, `alternating` |
| `capabilities` | Property. A dictionary of what the driver supports. The library does not set its keys | none |
| `set_led(led_idx, color, immediate=True)` | Sets one LED | `chase`, `fill`, `refill`, `bounce`, `alternating` |
| `fill(color)` | Sets all LEDs | `breathe`, `chase`, `blink`, `alternating` |
| `show()` | Sends the kept values to the LEDs | `alternating` |
| `shutdown()` | Cleans up and turns the LEDs off | none |
| `get_capabilities()` | Returns `capabilities`. The base class defines it | none |
| `scale_brightness(color_val, bright_val)` | Static method. Returns `color_val * bright_val`, with a maximum of 255. The base class defines it | none |

---
[Home](index.md) · [Next →](animations.md)
