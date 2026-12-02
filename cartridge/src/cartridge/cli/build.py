import argparse
import subprocess


def build(args: argparse.Namespace):
    print("Starting build..")
    subprocess.run(["make"], check=False)


def add_parser(commands: argparse._SubParsersAction[argparse.ArgumentParser]):
    build_parser = commands.add_parser("build", help="Build cartridge")
    build_parser.set_defaults(func=build)
