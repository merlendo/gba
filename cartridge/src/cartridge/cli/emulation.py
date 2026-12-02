import argparse
import subprocess


def emulation(args: argparse.Namespace):
    try:
        print("Starting emulation..")
        subprocess.run(["make", "emulation"], check=False)
    except KeyboardInterrupt:
        pass


def add_parser(commands: argparse._SubParsersAction[argparse.ArgumentParser]):
    emulation_parser = commands.add_parser("emulation", help="Start the emulator")
    emulation_parser.set_defaults(func=emulation)
