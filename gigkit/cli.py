"""Command line interface."""

import argparse
import sys

from gigkit import templates, workspace
from gigkit.errors import GigkitError


def _new(args):
    print(workspace.create(args.template, args.name))
    return 0


def _list(args):
    orders, problems = workspace.list_orders()
    for order in orders:
        print("\t".join(order[key]
                        for key in ("name", "template", "status", "created")))
    for problem in problems:
        print(f"gigkit: warning: {problem}", file=sys.stderr)
    return 0


def _templates(args):
    for template in templates.discover().values():
        print(f"{template.id}\t{template.title}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="gigkit",
        description="Turn a freelance order into a tested, packaged delivery.")
    commands = parser.add_subparsers(dest="command", required=True)

    new = commands.add_parser("new", help="create an order workspace")
    new.add_argument("template", help="template id (see 'templates')")
    new.add_argument("name", help="workspace folder name")
    new.set_defaults(run=_new)

    commands.add_parser("list", help="list order workspaces").set_defaults(run=_list)
    commands.add_parser("templates", help="list templates").set_defaults(run=_templates)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except (GigkitError, OSError) as exc:
        print(f"gigkit: error: {exc}", file=sys.stderr)
        return 1
