"""Add lead-pipeline fields to the Opportunity object. Dry-run unless --apply is given. Idempotent."""
import argparse
import sys

from twenty_client import Client, TwentyError, log

OBJECT = "opportunity"

FIELDS = [
    {
        "type": "SELECT",
        "name": "leadSource",
        "label": "Lead Source",
        "icon": "IconArrowsSplit",
        "options": [
            {"value": "WEBSITE", "label": "Website", "position": 0, "color": "blue"},
            {"value": "REFERRAL", "label": "Referral", "position": 1, "color": "green"},
            {"value": "OUTBOUND", "label": "Outbound", "position": 2, "color": "orange"},
            {"value": "OTHER", "label": "Other", "position": 3, "color": "gray"},
        ],
    },
    {"type": "NUMBER", "name": "leadScore", "label": "Lead Score", "icon": "IconStar"},
    {"type": "DATE_TIME", "name": "lastContactedAt", "label": "Last Contacted", "icon": "IconCalendarEvent"},
]


def plan(existing_names):
    return [f for f in FIELDS if f["name"] not in existing_names]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="really create fields (default: dry run)")
    args = ap.parse_args(argv)
    try:
        client = Client()
        obj = client.find_object(OBJECT)
        todo = plan({f["name"] for f in obj["fields"]})
        for f in FIELDS:
            log(("CREATE " if f in todo else "EXISTS ") + f["name"])
        if not args.apply:
            log("dry run: nothing written (use --apply)")
            return 0
        for f in todo:
            client.create_field(dict(f, objectMetadataId=obj["id"]))
            log("created " + f["name"])
    except TwentyError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
