"""Command line interface."""

import argparse
import sys

from gigkit import check, deliver, demo, quote, templates, workspace
from gigkit.errors import GigkitError


def _new(args):
    print(workspace.create(args.template, args.name))
    return 0


def _refuse(name, findings):
    for finding in findings:
        print(finding)
    print(f"{name}: not ready, {len(findings)} problem(s)")
    return 1


def _check(args):
    findings, tests_run = check.check(args.name)
    if findings:
        return _refuse(args.name, findings)
    print(f"{args.name}: clean, {tests_run} test(s) passed")
    return 0


def _deliver(args):
    result = deliver.deliver(args.name)
    if result.findings:
        return _refuse(args.name, result.findings)
    for path in result.left_out:
        print(f"left out: work/{path if path.isprintable() else ascii(path)}")
    print(result.zip_path)
    print(result.message_path)
    print("Nothing was sent. Review the zip and the message before you send them.")
    return 0


def _demo(args):
    ok, paths = demo.demo(args.out)
    for path in paths:
        print(path)
    if not ok:
        print("gigkit: error: part of the demo failed; see the report",
              file=sys.stderr)
        return 1
    return 0


def _list(args):
    orders, problems = workspace.list_orders()
    for order in orders:
        print("\t".join(order[key]
                        for key in ("name", "template", "status", "created")))
    for problem in problems:
        print(f"gigkit: warning: {problem}", file=sys.stderr)
    return 0


def _quote(args):
    result = quote.quote(args.package, args.tier, args.fee, args.packages)
    print(result.reply, end="", flush=True)
    # stderr, so that redirecting the reply to a file leaves this out.
    print(f"\n--- Owner only, do not send ---\n"
          f"Price {quote.money(result.price)}, platform fee "
          f"{(result.fee * 100).normalize():f}%, your net ${result.net:.2f}\n"
          "Nothing was sent. Prices are placeholders: check them before you reply.",
          file=sys.stderr)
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

    gate = commands.add_parser("check", help="pre-delivery check of a workspace")
    gate.add_argument("name", help="workspace folder name")
    gate.set_defaults(run=_check)

    pack = commands.add_parser(
        "deliver", help="check, then build the buyer zip and a draft message")
    pack.add_argument("name", help="workspace folder name")
    pack.set_defaults(run=_deliver)

    offer = commands.add_parser(
        "quote", help="draft a scope and price reply to a buyer")
    offer.add_argument("package", metavar="package-id",
                       help="such as script or landing-page")
    offer.add_argument("--tier", choices=quote.TIERS, default=quote.DEFAULT_TIER,
                       help="default: %(default)s")
    offer.add_argument("--fee", default=quote.DEFAULT_FEE,
                       help="platform fee as a fraction (default: %(default)s)")
    offer.add_argument("--packages", metavar="FILE", default=quote.PACKAGES_FILE,
                       help="use this package data instead of the built-in file")
    offer.set_defaults(run=_quote)

    show = commands.add_parser(
        "demo", help="run everything on made-up data and write a report")
    show.add_argument("--out", metavar="DIR", required=True,
                      help="folder for index.html and transcript.txt")
    show.set_defaults(run=_demo)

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
