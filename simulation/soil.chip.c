// Simulated capacitance register only. Not a complete seesaw device.
#include "wokwi-api.h"
#include <stdint.h>
#include <stdbool.h>

static uint32_t moisture;
static uint16_t reg, value;
static uint8_t written, pos;

static bool select_probe(void *ctx, uint32_t addr, bool read) {
  if (addr != 0x36) return false;
  if (!read) {
    reg = 0;
    written = 0;
  } else {
    uint32_t pct = attr_read(moisture);
    value = (written == 2 && reg == 0x0f10 && pct <= 100)
              ? 300 + 6 * pct : 0xffff;
    pos = 0;
  }
  return true;
}

static bool set_register(void *ctx, uint8_t byte) {
  if (written >= 2) return false;
  reg = (reg << 8) | byte;
  written++;
  return true;
}

static uint8_t read_byte(void *ctx) {
  if (pos == 0) { pos++; return value >> 8; }
  if (pos == 1) { pos++; return value & 255; }
  return 0xff;
}

void chip_init(void) {
  pin_init("VCC", INPUT);
  pin_init("GND", INPUT);
  moisture = attr_init("moisture", 65);
  const i2c_config_t bus = {
    .address = 0x36,
    .sda = pin_init("SDA", INPUT_PULLUP),
    .scl = pin_init("SCL", INPUT_PULLUP),
    .connect = select_probe,
    .write = set_register,
    .read = read_byte,
  };
  i2c_init(&bus);
}
