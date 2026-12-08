import argparse

import uvicorn


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(prog="music_assistant_radio")
    commands = parser.add_subparsers(dest="command", required=True)
    serve_parser: argparse.ArgumentParser = commands.add_parser("serve")
    serve_parser.add_argument("--port", type=int, default=80)
    arguments: argparse.Namespace = parser.parse_args()
    uvicorn.run("music_assistant_radio.app:app", host="0.0.0.0", port=arguments.port)
main()
