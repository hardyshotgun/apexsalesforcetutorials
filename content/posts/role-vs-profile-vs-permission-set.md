---
title: Role vs profile vs permission set: the Salesforce security model in plain English
description: Profiles and permission sets control what users can do. Roles and sharing control which records they can see. How the pieces fit together, with an interview-ready answer.
date: 2026-11-27
order: 4
category: Admin
tags: Security, Roles, Profiles, Permission sets, Interview prep
videos: 8IAUzbGCsO4, 5IgQtbSb7gM, ub1YIrz1Lhc
---

"What is the difference between a role and a profile?" is one of the most asked Salesforce interview questions. The short answer:

- **Profiles and permission sets** control **what a user can do**: which objects, fields, apps and system features they can use.
- **Roles** and **sharing** control **which records a user can see**.

{{video:8IAUzbGCsO4}}

## Profiles: the baseline

Every user has **exactly one** profile. It sets:

- object permissions (Read, Create, Edit, Delete, View All, Modify All)
- field-level security
- system permissions, such as *Export Reports*
- page layout and record type assignments
- login hours and IP ranges

Salesforce recommends keeping profiles minimal and granting most access through permission sets.

## Permission sets: add access, never remove it

A permission set **adds** permissions on top of the profile. A user can have many. Use them for access only some people need:

- *Sales Ops: Mass Update Opportunities*
- *Knowledge Authors*
- *Integration: Read Accounts*

**Permission set groups** bundle several permission sets into one assignment by job function. A **muting permission set** inside a group can switch off a specific permission for that group only.

## Roles: who sees whose records

Roles form a **hierarchy**. Users higher up can see the records owned by users below them. A sales manager sees their reps' opportunities because the manager's role sits above the reps' roles.

A role does **not** grant object access. If a profile cannot read Opportunities, no role will show them.

## The full record-access model

Record visibility is built in layers, from most restrictive to most open:

| Layer | What it does |
|---|---|
| Organization-wide defaults | The baseline for each object: Private, Public Read Only or Public Read/Write. |
| Role hierarchy | Opens access upward to managers. |
| Sharing rules | Opens access to groups or roles based on owner or criteria. |
| Teams and manual sharing | Opens individual records to specific people. |
| Restriction rules | Narrow what certain users see, for specific objects. |

Each layer after the defaults can only **open** access, except restriction rules. Set the defaults as strict as your most restricted user needs, then open up from there.

Winter '27 added an org-wide setting to **keep manual shares when a record's owner changes**. It is off by default. See [Winter '27 for admins](/blog/winter-27-flow-builder-and-user-features/).

{{video:5IgQtbSb7gM}}

## A troubleshooting example

*"A sales rep cannot see an opportunity."* Check in this order:

1. **Object access.** Does their profile or a permission set grant Read on Opportunity?
2. **Record access.** Use the **Sharing** button on the record, or *View Sharing Hierarchy*, to see why they do or do not have access.
3. **Field access.** If they can open the record but a field is missing, check field-level security, then the page layout.

Interviewers like this order because it shows you understand that object access and record access are separate.

## Interview-ready answer

> "A profile defines what a user can do: object and field permissions, system permissions and layouts. Every user has one, and best practice is to keep it minimal and add access with permission sets. A role defines what records a user can see through the role hierarchy, together with org-wide defaults and sharing rules. Profiles and permission sets answer 'what can I do?' Roles and sharing answer 'which records can I do it to?'"

{{video:ub1YIrz1Lhc}}
