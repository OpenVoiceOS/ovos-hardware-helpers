# ovos-hardware-helpers
<!-- agent-hint
covers: what the library gives a hardware driver, the install line, one LED example and the page list
source: pyproject.toml, ovos_hardware_helpers/led/__init__.py, ovos_hardware_helpers/led/animations.py, ovos_hardware_helpers/fan.py, ovos_hardware_helpers/switches.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`ovos-hardware-helpers` is a Python library for people who write hardware drivers for [OpenVoiceOS](https://github.com/OpenVoiceOS). It has base classes for LEDs, fans and switches. It also has LED animations that run on any driver built on the LED base class.

The library does not talk to hardware. Your driver does that. The library has no entry point, no `mycroft.conf` key and no bus message. The PHAL plugin that uses it supplies them.

## Install

```bash
uv pip install ovos_hardware_helpers
```

Install it in the environment of the plugin that imports it.

## Example

This driver has no hardware. It prints the state of four LEDs each time the animation sets them.

```python
from ovos_color_parser import sRGBAColor
from ovos_hardware_helpers.led import AbstractLed
from ovos_hardware_helpers.led.animations import BlinkLedAnimation


class PrintLed(AbstractLed):
    def __init__(self, count=4):
        self.state = [(0, 0, 0)] * count

    @property
    def num_leds(self):
        return len(self.state)

    @property
    def capabilities(self):
        return {"num_leds": self.num_leds}

    def set_led(self, led_idx, color, immediate=True):
        self.state[led_idx] = color
        if immediate:
            self.show()

    def fill(self, color):
        self.state = [color] * self.num_leds
        self.show()

    def show(self):
        print(self.state)

    def shutdown(self):
        self.fill((0, 0, 0))


leds = PrintLed()
BlinkLedAnimation(leds, sRGBAColor(0, 0, 255), num_blinks=2).start()
```

The program prints the LED list five times: off, blue, off, blue, off. Then it ends.

## Base classes

| Hardware | Base class | Module |
| :--- | :--- | :--- |
| LED ring or strip | `AbstractLed` | `ovos_hardware_helpers.led` |
| Fan | `AbstractFan` | `ovos_hardware_helpers.fan` |
| Buttons and mute switch | `AbstractSwitches` | `ovos_hardware_helpers.switches` |

Import each name from its module. The top-level package `ovos_hardware_helpers` exports no class.

`ovos-plugin-manager` also has these interfaces, under `ovos_plugin_manager.hardware`. Write a driver against `ovos_hardware_helpers`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [LED drivers](docs/led-drivers.md) | The members of `AbstractLed` and the animations that call each one |
| [LED animations](docs/animations.md) | The seven animations, their arguments, their timing and how to stop them |
| [Colors](docs/colors.md) | What `eval_color()` returns for each input |
| [Fans and switches](docs/fan-and-switches.md) | The members of `AbstractFan` and `AbstractSwitches` |
| [Building Hardware on OVOS](https://openvoiceos.github.io/beta-technical-manual/hardware-integrators/) | In the OVOS technical manual: how a driver goes into a PHAL plugin |

## Related projects

- [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL) loads hardware plugins.
- [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser) supplies the color types that this library uses.

## Credits

[builderjer](https://github.com/builderjer) is the author of the library.

## License

Apache-2.0. See [LICENSE](LICENSE).
