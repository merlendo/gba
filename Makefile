CC := arm-none-eabi-gcc
OBJCOPY := arm-none-eabi-objcopy
CFLAGS := -mcpu=arm7tdmi -mlittle-endian -nostdlib -ffreestanding 
BUILD := build
SRCFOLDER := src
SRC := $(SRCFOLDER)/bootstrap.S $(wildcard $(SRCFOLDER)/*.c)
PROGNAME ?= test
TARGET := $(BUILD)/$(PROGNAME)
CFLAGS += -Wl,-Map=$(TARGET).map -Wl,--print-memory-usage
LINKSCRIPT := $(SRCFOLDER)/gba.ld

# Variables for cartridge.
#ENTRY_POINT :=
#GAME_TITLE :=
#GAME_CODE :=
#MAKER_CODE :=
#DEVICE_TYPE :=
#SOFTWARE_VERSION :=

$(TARGET).gba: $(TARGET).bin
	cartridge header generate --binary $^ --output $@

$(TARGET).bin: $(TARGET).elf
	$(OBJCOPY) -O binary $^ $@

$(TARGET).elf: $(SRC) $(LINKSCRIPT)
	mkdir -p $(BUILD)
	$(CC) $(CFLAGS) -T $(LINKSCRIPT) -o $@ $(SRC)

clean:
	rm -rf $(BUILD)

emulation: $(TARGET).gba
	ayydbg --rom $^

.PHONY: clean emulation
