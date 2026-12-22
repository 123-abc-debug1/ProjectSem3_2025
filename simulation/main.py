"""Pico sensor demonstration. Inputs are simulated, not calibrated measurements."""
import time
from machine import Pin, I2C
import dht

ADDR = 0x36
DRY, WET = 300, 900  # arbitrary endpoints in the chip model only


def sample(bus, air):
    bus.writeto(ADDR, bytes([0x0F, 0x10]))
    time.sleep_ms(10)
    high, low = bus.readfrom(ADDR, 2)
    raw = (high << 8) | low
    if not DRY <= raw <= WET:
        raise ValueError("Invalid simulated soil response")
    soil = (raw - DRY) * 100 / (WET - DRY)
    air.measure()
    return raw, soil, air.temperature(), air.humidity()


def run():
    bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)
    air = dht.DHT22(Pin(16))
    time.sleep_ms(1200)
    print("Pico | simulated soil 0x36 + DHT22")
    print("n   raw   soil %   air C   RH %")
    n = 0
    while True:
        try:
            values = sample(bus, air)
            n += 1
            print("%-3d %3d   %5.1f   %5.1f  %5.1f" % ((n,) + values))
        except (OSError, ValueError) as exc:
            print("Sensor read failed:", exc)
        time.sleep_ms(2500)


if __name__ == "__main__":
    run()
