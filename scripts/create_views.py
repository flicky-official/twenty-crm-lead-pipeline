"""Create a 'Lead Pipeline' kanban view on Opportunity, grouped by stage. Dry-run unless --apply. Idempotent."""
import argparse
import sys

from twenty_client import Client, TwentyError, log

OBJECT = "opportunity"
VIEW_NAME = "Lead Pipeline"

Q_VIEWS = "query($o: String) { getViews(objectMetadataId: $o) { id name type } }"
M_CREATE = "mutation($i: CreateViewInput!) { createView(input: $i) { id name } }"
M_GROUP = "mutation($i: CreateViewGroupInput!) { createViewGroup(input: $i) { id } }"


Q_GROUPS = "query($v: String!) { getViewGroups(viewId: $v) { fieldValue } }"


def missing_options(options, have):
    return [o for o in options if o["value"] not in have]


def view_exists(views, name=VIEW_NAME):
    return any(v["name"] == name for v in views)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="really create the view (default: dry run)")
    args = ap.parse_args(argv)
    try:
        client = Client()
        obj = client.find_object(OBJECT)
        stage = next(f for f in obj["fields"] if f["name"] == "stage")
        views = client.graphql(Q_VIEWS, {"o": obj["id"]})["getViews"]
        if view_exists(views):
            log("EXISTS view " + VIEW_NAME)
            return 0
        log("CREATE view %s (kanban by stage, %d groups)" % (VIEW_NAME, len(stage["options"])))
        if not args.apply:
            log("dry run: nothing written (use --apply)")
            return 0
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
    except (TwentyError, StopIteration) as exc:
        print("error: %s" % (exc or "stage field not found"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
