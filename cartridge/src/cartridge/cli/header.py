import argparse

from cartridge.core.header import Header, parse_header
from cartridge.utils import load_bytes_file


def dump(args: argparse.Namespace):
    print(f"Dumping {args.gba_file}")
    header = parse_header(args.gba_file)
    header.display()


def generate(args: argparse.Namespace):
    header = Header(
        entry_point=int(args.entry_point, 16).to_bytes(4, "little"),
        game_title=args.game_title.encode(),
        game_code=args.game_code.encode(),
        maker_code=args.maker_code.encode(),
        device_type=args.device_type,
        software_version=args.software_version,
    )
    binary = load_bytes_file(args.binary_file)
    raw_output_file = header.raw + binary
    with open(args.output_file, "wb") as f:
        f.write(raw_output_file)
        print(f"Generation {args.output_file} from {args.binary_file}")


def add_parser(commands: argparse._SubParsersAction[argparse.ArgumentParser]):
    header_parser = commands.add_parser("header", help="Cartridge header interface")
    subcommands = header_parser.add_subparsers(
        title="Subcommands", dest="header_cmd", metavar="SUBCOMMAND", required=True
    )

    dump_parser = subcommands.add_parser("dump", help="Dump the GBA header")
    dump_parser.add_argument("gba_file", help="GBA file to dump")
    dump_parser.set_defaults(func=dump)

    gen_parser = subcommands.add_parser("generate", help="Generate header for binary")
    gen_parser.add_argument("-b", "--binary", required=True, dest="binary_file")
    gen_parser.add_argument("-o", "--output", required=True, dest="output_file")
    gen_parser.add_argument(
        "-ep", "--entry-point", required=False, dest="entry_point", default="0xea00002e"
    )
    gen_parser.add_argument(
        "-gt", "--game-title", required=False, dest="game_title", default="MYGAME"
    )
    gen_parser.add_argument(
        "-gc", "--game-code", required=False, dest="game_code", default="CTTF"
    )
    gen_parser.add_argument(
        "-mc", "--maker-code", required=False, dest="maker_code", default="00"
    )
    gen_parser.add_argument(
        "-dt",
        "--device-type",
        required=False,
        dest="device_type",
        type=int,
        default=0x00,
    )
    gen_parser.add_argument(
        "-sv",
        "--software-version",
        required=False,
        dest="software_version",
        type=int,
        default=0x00,
    )
    gen_parser.set_defaults(func=generate)
