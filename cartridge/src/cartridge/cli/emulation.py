import argparse


def emulation(args: argparse.Namespace):
    print("Starting emulation..")


def add_parser(commands: argparse._SubParsersAction[argparse.ArgumentParser]):
    emulation_parser = commands.add_parser("emulation", help="Start the emulator")
    emulation_parser.set_defaults(func=emulation)
