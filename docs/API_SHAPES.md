# Twenty API shapes (verified read-only against Twenty v2.65.1)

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
The REST write itself is UNVERIFIED (no write was approved).

## Views (GraphQL at `POST /metadata`) - input types VERIFIED, mutations NOT executed
- Mutations: `createView(input)`, `createViewField(input)`, `createManyViewFields(inputs)`, `createViewGroup(input)`, `createManyViewGroups(inputs)`, plus filter/sort variants.
- Queries: `getViews(objectMetadataId, viewTypes)`, `getViewGroups(viewId)`, `getViewFields(viewId)`.
- `CreateViewInput`: `name: String!`, `objectMetadataId: UUID!`, `icon: String!`, optional `type: ViewType`, `key: ViewKey`, `position`, `mainGroupByFieldMetadataId: UUID`, `isCompact`, `kanbanColumnWidth`, `isPrivate`, and others.
- `ViewType`: TABLE, KANBAN, CALENDAR, LIST, INBOX, and widget types. `ViewKey`: INDEX only.
- `CreateViewGroupInput`: `fieldValue: String!`, `viewId: UUID!`, optional `isVisible`, `position`.
- `CreateViewFieldInput`: `fieldMetadataId: UUID!`, `viewId: UUID!`, optional `isVisible`, `size`, `position`.
- The response selection sets used by the scripts are UNVERIFIED.

## Not working
- `GET /rest/metadata/open-api` did not return parseable JSON; not used.
