# Twenty API shapes (checked against Twenty v2.65.1)

Auth: `Authorization: Bearer <API key>` on every call. Base URL `http://127.0.0.1:3010`.

## Objects and fields (REST) - VERIFIED
- `GET /rest/metadata/objects` -> 200. Body: `{"data": [ {object}, ... ]}` (a plain list).
- Each object has `id`, `nameSingular`, `namePlural`, `isSystem`, and `fields` (list).
- Custom-able objects present: person, company, task, dashboard, note, opportunity.
- Opportunity field names: name, amount (CURRENCY), closeDate (DATE_TIME), stage (SELECT), position, company, pointOfContact, owner, and others.
- Field shape: `id`, `type`, `name`, `label`, `description`, `icon`, `isActive`, `isNullable`, `defaultValue`, `options`, `objectMetadataId`.
- SELECT option shape: `{id, value, label, position, color}`. `defaultValue` is a quoted string such as `"'NEW'"`.
- Opportunity `stage` options: NEW, SCREENING, MEETING, PROPOSAL, CUSTOMER.

## Create field - input fields VERIFIED via GraphQL introspection, write NOT executed
`POST /rest/metadata/fields` body follows `CreateFieldInput`:
type, name, label, description, icon, isActive, isSystem, isUIEditable, isUIReadOnly, isNullable, isUnique, isSearchable, isAuditLogged, defaultValue, options, settings, formula, objectMetadataId, isLabelSyncedWithName, isRemoteCreation, relationCreationPayload, morphRelationsCreationPayload.
The REST write is exercised by `scripts/add_fields.py --apply`; results are in the README claims table.

## Views (GraphQL at `POST /metadata`) - input types and mutations exercised by `scripts/create_views.py`
- Mutations: `createView(input)`, `createViewField(input)`, `createManyViewFields(inputs)`, `createViewGroup(input)`, `createManyViewGroups(inputs)`, plus filter/sort variants.
- Queries: `getViews(objectMetadataId, viewTypes)`, `getViewGroups(viewId)`, `getViewFields(viewId)`.
- `CreateViewInput`: `name: String!`, `objectMetadataId: UUID!`, `icon: String!`, optional `type: ViewType`, `key: ViewKey`, `position`, `mainGroupByFieldMetadataId: UUID`, `isCompact`, `kanbanColumnWidth`, `isPrivate`, and others.
- `ViewType`: TABLE, KANBAN, CALENDAR, LIST, INBOX, and widget types. `ViewKey`: INDEX only.
- `CreateViewGroupInput`: `fieldValue: String!`, `viewId: UUID!`, optional `isVisible`, `position`.
- `CreateViewFieldInput`: `fieldMetadataId: UUID!`, `viewId: UUID!`, optional `isVisible`, `size`, `position`.
- `getViews` takes `objectMetadataId` as `String`, not `UUID!`; `getViewGroups` takes `viewId: String!`.
- Creating a view with `mainGroupByFieldMetadataId` makes Twenty create the view groups itself. Adding them again produces duplicates, so only missing ones are added.
- `createViewFilter(input: CreateViewFilterInput!)` with `viewId`, `fieldMetadataId`, `operand` (for example `IS_NOT`) and `value`. For a SELECT field, `value` is a JSON array string such as `["DO_NOT_CONTACT"]`; `getViewFilters(viewId)` returns it unchanged.
- `deleteView(id: String)` returns `true`.

## Not working
- `GET /rest/metadata/open-api` did not return parseable JSON; not used.
