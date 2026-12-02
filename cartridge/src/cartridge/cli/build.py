import argparse


def build(args: argparse.Namespace):
    print("Starting emulation..")


def add_parser(commands: argparse._SubParsersAction[argparse.ArgumentParser]):
    build_parser = commands.add_parser("build", help="Build cartridge")
    build_parser.set_defaults(func=build)
