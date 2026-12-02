import argparse

from cartridge.cli import build, emulation, header


def main():
    parser = argparse.ArgumentParser(
        prog="cartridge",
        description="SDK for Game Boy Advance programming",
    )
    commands = parser.add_subparsers(
        title="Commands", dest="command", metavar="COMMAND", required=True
    )
    build.add_parser(commands)
    emulation.add_parser(commands)
    header.add_parser(commands)

    args = parser.parse_args()
    args.func(args)
