"""Add lead-pipeline fields to Opportunity and People. Dry-run unless --apply is given. Idempotent."""
import argparse
import sys

from twenty_client import Client, TwentyError, log

OPPORTUNITY_FIELDS = [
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


LEAD_STATUSES = [
    ("NEW", "New", "blue"),
    ("CONTACTED", "Contacted", "sky"),
    ("FOLLOW_UP_DUE", "Follow-up due", "orange"),
    ("CONSULTATION_BOOKED", "Consultation booked", "purple"),
    ("CLIENT", "Client", "green"),
    ("NOT_INTERESTED", "Not interested", "gray"),
    ("DO_NOT_CONTACT", "Do not contact", "red"),
]

PEOPLE_FIELDS = [
    {
        "type": "SELECT",
        "name": "leadStatus",
        "label": "Lead Status",
        "icon": "IconProgressCheck",
        "defaultValue": "'NEW'",
        "options": [
            {"value": v, "label": label, "position": i, "color": color}
            for i, (v, label, color) in enumerate(LEAD_STATUSES)
        ],
    },
    {"type": "DATE", "name": "nextFollowUp", "label": "Next Follow-up", "icon": "IconCalendarEvent"},
    {
        "type": "BOOLEAN",
        "name": "marketingOptIn",
        "label": "Marketing Opt-in",
        "icon": "IconMail",
        "defaultValue": False,
    },
]

# object nameSingular -> fields to ensure
FIELDS_BY_OBJECT = {"opportunity": OPPORTUNITY_FIELDS, "person": PEOPLE_FIELDS}
FIELDS = OPPORTUNITY_FIELDS  # kept for backwards compatibility


def plan(existing_names, fields=None):
    fields = OPPORTUNITY_FIELDS if fields is None else fields
    return [f for f in fields if f["name"] not in existing_names]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="really create fields (default: dry run)")
    args = ap.parse_args(argv)
    try:
        client = Client()
        for object_name, fields in FIELDS_BY_OBJECT.items():
            obj = client.find_object(object_name)
            todo = plan({f["name"] for f in obj["fields"]}, fields)
            for f in fields:
                log(("CREATE " if f in todo else "EXISTS ") + object_name + "." + f["name"])
            if not args.apply:
                continue
            for f in todo:
                client.create_field(dict(f, objectMetadataId=obj["id"]))
                log("created %s.%s" % (object_name, f["name"]))
        if not args.apply:
            log("dry run: nothing written (use --apply)")
    except TwentyError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
