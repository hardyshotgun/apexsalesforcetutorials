---
title: Winter '27 for developers: bigger heap limits and the "latest" REST version
description: The Apex heap limit roughly doubles in Winter '27, the REST API accepts "latest" as a version, and flows can now run with user permissions. What each change means for your code.
date: 2026-11-27
order: 8
category: Release notes
tags: Winter '27, Apex, REST API, Governor limits
videos: ThODDrvBxD8, Ir-om3UcbLs
---

Most Winter '27 coverage is about Flow. For developers, three changes matter more: a higher heap limit, a new way to address the REST API version, and a user-context option for flows that call your Apex.

> **Source:** limit values and feature details come from Salesforce Ben's [Winter '27 team features roundup](https://www.salesforceben.com/salesforce-winter-27-is-live-12-features-to-share-with-your-team/). Code samples and recommendations are ours. Confirm limits in the release notes for your org before relying on them.

## Apex heap limits go up

| Context | Before Winter '27 | Winter '27 |
|---|---|---|
| Synchronous | 6 MB | 10 MB |
| Asynchronous | 12 MB | 25 MB |

Heap is the memory your transaction uses for variables, collections and query results. Large JSON payloads, big maps of records and string building in loops are the usual reasons code hits the limit.

Salesforce added a setting, **Enforce the Summer '26 Apex heap limit**, to ease the transition. Read your current limit at runtime instead of hard-coding it:

```apex
Integer used = Limits.getHeapSize();
Integer max  = Limits.getLimitHeapSize();

if (used > max * 0.8) {
    // Hand the remaining work to an async job instead of failing
    System.enqueueJob(new ProcessRemainingRecords(pendingIds));
}
```

### Do not use the extra room as a reason to skip bulkification

A higher ceiling hides inefficient code for a while. The usual fixes still apply:

- Query only the fields you need.
- Use SOQL `for` loops for large result sets. They fetch records in chunks of 200.
- Clear large collections you are done with (`bigList.clear()` or set them to `null`).
- Parse large JSON with `JSONParser` instead of deserializing everything into memory at once.

{{video:ThODDrvBxD8}}

## "latest" as the REST API version

Integrations can now call the REST API without naming a version number:

```bash
GET /services/data/latest/sobjects/Account/describe
```

This is useful for scripts, Postman collections and quick tests, because they no longer go stale every release.

**Our recommendation:** keep production integrations pinned to a specific version, such as `/services/data/v66.0/`. API behavior can change between versions. A pinned version means a Salesforce release cannot change your integration's behavior without a deliberate upgrade. Use `latest` where you want the newest behavior and can tolerate change.

## Flows that run with user permissions

Screen and autolaunched flows have a new run context, **User Context, Enforces User Permissions**. If your invocable Apex is called from such a flow, check how it handles data access.

Apex has had user-mode database operations for a while. If a flow runs in user context, make the Apex it calls enforce the same rules:

```apex
public with sharing class CaseActions {
    @InvocableMethod(label='Escalate cases')
    public static void escalate(List<Id> caseIds) {
        List<Case> cases = [
            SELECT Id, Priority FROM Case
            WHERE Id IN :caseIds
            WITH USER_MODE
        ];
        for (Case c : cases) {
            c.Priority = 'High';
        }
        Database.update(cases, AccessLevel.USER_MODE);
    }
}
```

`with sharing` enforces record sharing. `WITH USER_MODE` and `AccessLevel.USER_MODE` also enforce object and field permissions.

## Smaller changes worth knowing

- **Flow Test Mode with mock output** lets admins test flows that call your external services without a live endpoint. Agree with your admins on what the mock responses should look like.
- **Field history tracking on User** is generally available for up to 20 fields, so you may no longer need custom audit triggers on User.
- **Enable Profile Filtering is enforced.** Code or components that show other users' profile names to non-admins may now show less. Users without *View All Profiles* only see their own profile name.

## Before you deploy

Deployment rules have not changed. You still need at least 75% Apex test coverage across the org, every trigger needs some coverage, and all tests must pass.

{{video:Ir-om3UcbLs}}
