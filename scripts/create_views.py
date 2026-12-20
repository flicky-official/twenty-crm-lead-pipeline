"""Create the 'Lead Pipeline' kanban (Opportunity, by stage) and the 'Marketing list' table
(People, excluding DO_NOT_CONTACT). Dry-run unless --apply. Idempotent."""
import argparse
import json
import sys

from twenty_client import Client, TwentyError, log

VIEW_NAME = "Lead Pipeline"
MARKETING_VIEW_NAME = "Marketing list"
EXCLUDED_STATUS = "DO_NOT_CONTACT"

Q_VIEWS = "query($o: String) { getViews(objectMetadataId: $o) { id name type } }"
M_CREATE = "mutation($i: CreateViewInput!) { createView(input: $i) { id name } }"
M_GROUP = "mutation($i: CreateViewGroupInput!) { createViewGroup(input: $i) { id } }"
M_FILTER = "mutation($i: CreateViewFilterInput!) { createViewFilter(input: $i) { id } }"
Q_GROUPS = "query($v: String!) { getViewGroups(viewId: $v) { fieldValue } }"


def missing_options(options, have):
    return [o for o in options if o["value"] not in have]


def view_exists(views, name=VIEW_NAME):
    return any(v["name"] == name for v in views)


def marketing_filter_value():
    """Value for an IS_NOT filter on a SELECT field: a JSON array string of option values."""
    return json.dumps([EXCLUDED_STATUS])


def field_named(obj, name):
    for f in obj["fields"]:
        if f["name"] == name:
            return f
    raise TwentyError("field not found: %s.%s" % (obj["nameSingular"], name))


def ensure_lead_pipeline(client, apply):
    obj = client.find_object("opportunity")
    stage = field_named(obj, "stage")
    views = client.graphql(Q_VIEWS, {"o": obj["id"]})["getViews"]
    if view_exists(views, VIEW_NAME):
        log("EXISTS view " + VIEW_NAME)
        return
    log("CREATE view %s (kanban by stage, %d groups)" % (VIEW_NAME, len(stage["options"])))
    if not apply:
        return
    created = client.graphql(M_CREATE, {"i": {
        "name": VIEW_NAME, "objectMetadataId": obj["id"], "icon": "IconLayoutKanban",
        "type": "KANBAN", "mainGroupByFieldMetadataId": stage["id"],
    }})["createView"]
    # Twenty creates the groups itself when mainGroupByFieldMetadataId is set;
    # only add the ones that are still missing (verified: adding all duplicated them).
    have = {g["fieldValue"] for g in client.graphql(Q_GROUPS, {"v": created["id"]})["getViewGroups"]}
    for opt in missing_options(stage["options"], have):
        client.graphql(M_GROUP, {"i": {
            "viewId": created["id"], "fieldValue": opt["value"],
            "position": opt["position"], "isVisible": True,
        }})
    log("created view " + VIEW_NAME)


def ensure_marketing_list(client, apply):
    obj = client.find_object("person")
    views = client.graphql(Q_VIEWS, {"o": obj["id"]})["getViews"]
    if view_exists(views, MARKETING_VIEW_NAME):
        log("EXISTS view " + MARKETING_VIEW_NAME)
        return
    log("CREATE view %s (table, leadStatus is not %s)" % (MARKETING_VIEW_NAME, EXCLUDED_STATUS))
    if not apply:
        if not any(f["name"] == "leadStatus" for f in obj["fields"]):
            log("note: person.leadStatus does not exist yet; run add_fields.py --apply first")
        return
    status = field_named(obj, "leadStatus")
    created = client.graphql(M_CREATE, {"i": {
        "name": MARKETING_VIEW_NAME, "objectMetadataId": obj["id"], "icon": "IconMail", "type": "TABLE",
    }})["createView"]
    client.graphql(M_FILTER, {"i": {
        "viewId": created["id"], "fieldMetadataId": status["id"],
        "operand": "IS_NOT", "value": marketing_filter_value(),
    }})
    log("created view " + MARKETING_VIEW_NAME)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="really create the views (default: dry run)")
    args = ap.parse_args(argv)
    try:
        client = Client()
        ensure_lead_pipeline(client, args.apply)
        ensure_marketing_list(client, args.apply)
        if not args.apply:
            log("dry run: nothing written (use --apply)")
    except TwentyError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

