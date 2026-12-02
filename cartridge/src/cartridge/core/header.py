from typing import overload

from cartridge.utils import load_gba_rom

NINTENDO_LOGO = b"$\xff\xaeQi\x9a\xa2!=\x84\x82\n\x84\xe4\t\xad\x11$\x8b\x98\xc0\x81\x7f!\xa3R\xbe\x19\x93\t\xce \x10FJJ\xf8'1\xecX\xc7\xe83\x82\xe3\xce\xbf\x85\xf4\xdf\x94\xceK\t\xc1\x94V\x8a\xc0\x13r\xa7\xfc\x9f\x84Ms\xa3\xca\x9aaX\x97\xa3'\xfc\x03\x98v#\x1d\xc7a\x03\x04\xaeV\xbf8\x84\x00@\xa7\x0e\xfd\xffR\xfe\x03o\x950\xf1\x97\xfb\xc0\x85`\xd6\x80%\xa9c\xbe\x03\x01N8\xe2\xf9\xa24\xff\xbb>\x03Dx\x00\x90\xcb\x88\x11:\x94e\xc0|c\x87\xf0<\xaf\xd6%\xe4\x8b8\n\xacr!\xd4\xf8\x07"


class ParsingHeaderError(Exception):
    pass


class EntryPoint:
    def __init__(self, raw: bytes):
        self.raw = raw
        self.valid = False
        self.opcode = self._get_opcode()

    def print_raw(self):
        return hex(int.from_bytes(self.raw, "little"))

    def _get_opcode(self):
        instruction = self.raw[::-1]
        cond = instruction[0] >> 4
        L = instruction[0] & 0x0F
        offset = instruction[1:]

        if cond != 0xE or L != 0xA:
            return ""
        raw_addr = int.from_bytes(offset) * 4 + 8
        addr = hex(raw_addr)
        self.valid = True
        return f"b {addr}"


class GameCode:
    def __init__(self, raw: bytes):
        self.raw = raw
        self.unique_code = raw.decode()[0]
        self.short_title = raw.decode()[1:2]
        self.destination_laguage = raw.decode()[3]

    def get_code(self):
        match self.unique_code:
            case "A":
                return "Older titles (2001..2003)"
            case "B":
                return "Newer titles (2003..)"
            case "C":
                return "Not used yet"
            case "F":
                return "Famicom/Classic NES Series"
            case "K":
                return "Yoshi and Koro Koro Puzzle (acceleration sensor)"
            case "P":
                return "e-Reader (dot-code scanner)"
            case "R":
                return (
                    "Warioware Twisted (cartridge with rumble and z-axis gyro sensor)"
                )
            case "U":
                return "Boktai 1 and 2 (cartridge with RTC and solar sensor)"
            case "V":
                return "Drill Dozer (cartridge with rumble)"
            case _:
                return self.unique_code

    def get_language(self):
        match self.destination_laguage:
            case "D":
                return "German"
            case "E":
                return "USA/English"
            case "F":
                return "French"
            case "I":
                return "Italian"
            case "J":
                return "Japan"
            case "P":
                return "Europe/Elsewhere"
            case "S":
                return "Spain"
            case _:
                return self.destination_laguage


# using https://gbdev.gg8.se/wiki/articles/The_Cartridge_Header
LICENSEE_CODES = {
    "00": "none",
    "01": "Nintendo",
    "08": "Capcom",
    "13": "Electronic Arts",
    "18": "Hudson Soft",
    "19": "b-ai",
    "20": "kss",
    "22": "pow",
    "24": "PCM Complete",
    "25": "san-x",
    "28": "Kemco Japan",
    "29": "seta",
    "30": "Viacom",
    "31": "Nintendo",
    "32": "Bandai",
    "33": "Ocean/Acclaim",
    "34": "Konami",
    "35": "Hector",
    "37": "Taito",
    "38": "Hudson",
    "39": "Banpresto",
    "41": "Ubi Soft",
    "42": "Atlus",
    "44": "Malibu",
    "46": "angel",
    "47": "Bullet-Proof",
    "49": "irem",
    "50": "Absolute",
    "51": "Acclaim",
    "52": "Activision",
    "53": "American sammy",
    "54": "Konami",
    "55": "Hi tech entertainment",
    "56": "LJN",
    "57": "Matchbox",
    "58": "Mattel",
    "59": "Milton Bradley",
    "60": "Titus",
    "61": "Virgin",
    "64": "LucasArts",
    "67": "Ocean",
    "69": "Electronic Arts",
    "70": "Infogrames",
    "71": "Interplay",
    "72": "Broderbund",
    "73": "sculptured",
    "75": "sci",
    "78": "THQ",
    "79": "Accolade",
    "80": "misawa",
    "83": "lozc",
    "86": "tokuma shoten i*",
    "87": "tsukuda ori*",
    "91": "Chunsoft",
    "92": "Video system",
    "93": "Ocean/Acclaim",
    "95": "Varie",
    "96": "Yonezawa/s'pal",
    "97": "Kaneko",
    "99": "Pack in soft",
    "A4": "Konami (Yu-Gi-Oh!)",
}


class MarkerCode:
    def __init__(self, raw: bytes):
        self.raw = raw

    def get_licensee(self) -> str:
        return LICENSEE_CODES.get(self.raw.decode(), f"Unknown ({self.raw.decode()})")


class Header:
    @overload
    def __init__(self, raw: bytes): ...

    @overload
    def __init__(
        self,
        *,
        entry_point: bytes,
        game_title: bytes | None = None,
        game_code: bytes | None = None,
        maker_code: bytes | None = None,
        device_type: int | None = None,
        software_version: int | None = None,
    ): ...

    def __init__(
        self,
        raw: bytes | None = None,
        entry_point: bytes | None = None,
        game_title: bytes | None = None,
        game_code: bytes | None = None,
        maker_code: bytes | None = None,
        device_type: int | None = None,
        software_version: int | None = None,
    ):

        # Pasing directly the bytes.
        if raw:
            self.raw = raw
            self.entry_point = EntryPoint(self.raw[0x00 : 0x00 + 4])
            if not self.entry_point.valid:
                raise ParsingHeaderError(
                    f"Entry point not valid {self.entry_point.print_raw()}"
                )
            self.nintendo_logo = self.raw[0x04 : 0x04 + 156]
            if self.nintendo_logo != NINTENDO_LOGO:
                raise ParsingHeaderError("Nintendo logo not valid")
            self.game_title = self.raw[0xA0 : 0xA0 + 12]
            self.game_code = GameCode(self.raw[0xAC : 0xAC + 4])
            self.marker_code = MarkerCode(self.raw[0xB0 : 0xB0 + 2])
            self.fixed_value = self.raw[0xB2]
            if self.fixed_value != 0x96:
                raise ParsingHeaderError(f"Fixed value not valid {self.fixed_value}")
            self.main_unit_code = self.raw[0xB3]
            self.device_type = self.raw[0xB4]
            self.reserved_area = self.raw[0xB5 : 0xB5 + 7]
            if self.reserved_area != bytes(7):
                raise ParsingHeaderError(
                    f"Reserved area must be filled with 0x00 {self.reserved_area}"
                )
            self.software_version = self.raw[0xBC]
            self.complement_check = self.raw[0xBD]
            self.second_reserved_area = self.raw[0xBE : 0xBE + 2]
            if self.second_reserved_area != bytes(2):
                raise ParsingHeaderError(
                    f"Second reserved area must be filled with 0x00 {self.second_reserved_area}"
                )
        # Passing the necessary arguments.
        else:
            if not entry_point:
                raise TypeError("entry_point is required")
            self.entry_point = EntryPoint(entry_point)
            if not self.entry_point.valid:
                raise ParsingHeaderError(
                    f"Entry point not valid {self.entry_point.print_raw()}"
                )
            self.nintendo_logo = NINTENDO_LOGO
            if not game_title:
                raise TypeError("game_title is required")
            self.game_title = game_title[:12].ljust(12, b"\x00")
            if not game_code:
                raise TypeError("game_code is required")
            self.game_code = GameCode(game_code)
            if not maker_code:
                raise TypeError("maker_code is required")
            self.maker_code = MarkerCode(maker_code)
            self.fixed_value = 0x96
            self.main_unit_code = 0x00
            self.device_type = device_type or 0x00
            self.reserved_area = bytes(7)
            self.software_version = software_version or 0x00
            self.raw = (
                self.entry_point.raw
                + self.nintendo_logo
                + self.game_title
                + self.game_code.raw
                + self.maker_code.raw
                + self.fixed_value.to_bytes(1, "little")
                + self.main_unit_code.to_bytes(1, "little")
                + self.device_type.to_bytes(1, "little")
                + self.reserved_area
                + self.software_version.to_bytes(1, "little")
            )

            self.complement_check = checksum_header(self.raw)
            self.second_reserved_area = bytes(2)
            self.raw += self.complement_check.to_bytes(1, "little")
            self.raw += self.second_reserved_area

    def display(self):
        title = "HEADER"
        body = ""
        body += f"Entry point      : raw={self.entry_point.print_raw()} opcode={self.entry_point.opcode} valid={self.entry_point.valid}\n"
        body += f"Game title       : {self.game_title.decode()}\n"
        body += f"Game code        : code={self.game_code.raw.decode()} meaning={self.game_code.get_code()} language={self.game_code.get_language()}\n"
        body += f"Marker code      : id={self.marker_code.raw.decode()} licensee={self.marker_code.get_licensee()}\n"
        fixed_value_valid = self.fixed_value == 0x96
        body += (
            f"Fixed value      : {hex(self.fixed_value)} valid={fixed_value_valid}\n"
        )
        body += f"Unit code        : {hex(self.main_unit_code)}\n"
        body += f"Device type      : {hex(self.device_type)}\n"
        body += f"Software version : {hex(self.software_version)}\n"
        our = checksum_header(self.raw)
        valid = self.complement_check == our
        body += f"Complement check : rom={hex(self.complement_check)} our={hex(our)} valid={valid}"
        longest_row = max([len(row) for row in body.split("\n")])
        print("=" * longest_row)
        print(" " * (longest_row // 2 - (len(title) // 2)), title)
        print("=" * longest_row)
        print(body)


def checksum_header(rom: bytes) -> int:
    chk = 0
    for i in range(0xA0, 0xBC + 1):
        chk = chk - rom[i]
    chk = (chk - 0x19) & 0xFF
    return chk


def load_header(rom: bytes) -> bytes:
    return rom[:192]


def parse_header(file_path: str) -> Header:
    rom = load_gba_rom(file_path)
    header_raw = load_header(rom)
    header = Header(header_raw)
    return header
