# Fans and switches
<!-- agent-hint
covers: the members of AbstractFan and AbstractSwitches
source: ovos_hardware_helpers/fan.py, ovos_hardware_helpers/switches.py
generated: no
verify: python3 docs/check_examples.py
see: docs/led-drivers.md
-->

This page shows how to write a fan driver and a switch driver. The two base classes do not inherit from `abc.ABC`, so Python makes an instance of a class that lacks a method.

## Fan

`write_duty` is your code that sets the fan output.

```python
from ovos_hardware_helpers.fan import AbstractFan


class PwmFan(AbstractFan):
    def __init__(self, write_duty):
        self._write_duty = write_duty
        self._percent = 0

    def set_fan_speed(self, percent):
        self._percent = max(0, min(100, percent))
        self._write_duty(self._percent)

    def get_fan_speed(self):
        return self._percent

    def get_cpu_temp(self):
        return -1.0  # no temperature sensor

    def shutdown(self):
        self.set_fan_speed(30)  # a safe speed for your board
```

| Member | What it must do |
| :--- | :--- |
| `set_fan_speed(percent)` | Set the fan speed, from 0 to 100. The base class does not limit the value |
| `get_fan_speed()` | Return the fan speed, from 0 to 100 |
| `get_cpu_temp()` | Return the CPU temperature in degrees Celsius, or `-1.0` when there is no value. The base method returns `-1.0` |
| `shutdown()` | Clean up and set the fan to a reasonable speed |

## Switches

The library reads no pin and calls no `on_` method. Your driver calls these methods when the hardware changes.

```python
from ovos_hardware_helpers.switches import AbstractSwitches


class LogSwitches(AbstractSwitches):
    @property
    def capabilities(self):
        return {"action": True, "volume": True, "mute": True}

    def on_action(self):
        print("action")

    def on_vol_up(self):
        print("volume up")

    def on_vol_down(self):
        print("volume down")

    def on_mute(self):
        print("mute")

    def on_unmute(self):
        print("unmute")

    def shutdown(self):
        pass
```

| Member | When your driver calls it, or what it returns |
| :--- | :--- |
| `capabilities` | Property. A dictionary of what the object supports. The library does not set its keys |
| `on_action()` | The action button is pressed |
| `on_vol_up()` | The volume up button is pressed |
| `on_vol_down()` | The volume down button is pressed |
| `on_mute()` | The mute switch is activated |
| `on_unmute()` | The mute switch is deactivated |
| `shutdown()` | Cleans up |
| `get_capabilities()` | Returns `capabilities`. The base class defines it |

---
[← Prev](colors.md) · [Home](index.md)
