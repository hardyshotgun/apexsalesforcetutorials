---
title: Salesforce governor limits explained, with code that stays inside them
description: What governor limits are, the limits you will hit first, and how to bulkify Apex so a trigger works the same for 1 record or 200. Includes before and after code.
date: 2026-11-27
order: 5
category: Apex
tags: Apex, Governor limits, Triggers, Interview prep
videos: ThODDrvBxD8, lMtVZ0qRCQ4
---

Salesforce is multi-tenant: thousands of companies share the same servers. Governor limits stop any one transaction from using more than its share of database, CPU or memory. Exceed one and the platform throws a `LimitException` that **cannot be caught**, so the whole transaction rolls back.

That is why the question comes up in almost every Salesforce developer interview.

{{video:ThODDrvBxD8}}

## The limits you will hit first

Limits apply **per transaction**. A transaction is everything that runs from one event, for example a record save that fires triggers, flows and further triggers.

| Limit | Synchronous | Asynchronous |
|---|---|---|
| SOQL queries | 100 | 200 |
| Records returned by SOQL | 50,000 | 50,000 |
| DML statements | 150 | 150 |
| Records processed by DML | 10,000 | 10,000 |
| CPU time | 10 seconds | 60 seconds |
| Heap size | 6 MB (10 MB from Winter '27) | 12 MB (25 MB from Winter '27) |
| HTTP callouts | 100 | 100 |
| `@future` calls | 50 | 0 from batch or future |

Data loads, integrations and bulk updates send triggers up to **200 records at a time**. Code that works for one record in the UI can fail on the first data load.

## The classic mistake: a query inside a loop

This trigger copies the account's billing city onto new contacts:

```apex
// Fails when 101 or more contacts are inserted at once
trigger ContactTrigger on Contact (before insert) {
    for (Contact c : Trigger.new) {
        Account a = [SELECT BillingCity FROM Account WHERE Id = :c.AccountId];
        c.MailingCity = a.BillingCity;
    }
}
```

Insert 200 contacts and the loop runs 200 queries. The 101st throws `System.LimitException: Too many SOQL queries: 101`.

## The fix: collect, query once, then use a map

```apex
trigger ContactTrigger on Contact (before insert) {
    // 1. Collect the Ids you need
    Set<Id> accountIds = new Set<Id>();
    for (Contact c : Trigger.new) {
        if (c.AccountId != null) {
            accountIds.add(c.AccountId);
        }
    }

    // 2. One query for all of them
    Map<Id, Account> accounts = new Map<Id, Account>(
        [SELECT Id, BillingCity FROM Account WHERE Id IN :accountIds]
    );

    // 3. Look up from memory instead of the database
    for (Contact c : Trigger.new) {
        Account a = accounts.get(c.AccountId);
        if (a != null && c.MailingCity == null) {
            c.MailingCity = a.BillingCity;
        }
    }
}
```

One query, whether 1 or 200 records come in. This collect, query, map pattern is called **bulkification**.

The same rule applies to DML. Add records to a list inside the loop and call `update` once after it.

## Five habits that keep you inside the limits

1. **No SOQL or DML inside loops.** Ever.
2. **One trigger per object**, delegating to a handler class. Several triggers on one object share the same limits, in an order you do not control.
3. **Query only what you need.** Select the fields you use and filter with `WHERE`.
4. **Use SOQL `for` loops for large data.** They return records in chunks of 200 and keep heap usage low:

```apex
for (List<Account> chunk : [SELECT Id, Name FROM Account WHERE Industry = 'Energy']) {
    // process up to 200 records at a time
}
```

5. **Move heavy work to async Apex.** Async transactions get higher limits. See our guide to [@future, Queueable and Batch Apex](/blog/future-vs-queueable-vs-batch-apex/).

## Check your usage at runtime

The `Limits` class tells you where you stand:

```apex
System.debug('SOQL: ' + Limits.getQueries() + ' / ' + Limits.getLimitQueries());
System.debug('DML rows: ' + Limits.getDmlRows() + ' / ' + Limits.getLimitDmlRows());
System.debug('CPU ms: ' + Limits.getCpuTime() + ' / ' + Limits.getLimitCpuTime());
```

The debug log also prints a **Limit usage** summary at the end of every transaction.

## How to answer in an interview

> "Governor limits are per-transaction caps that keep one tenant from using too many shared resources. The ones I watch most are 100 SOQL queries and 150 DML statements in synchronous code. I stay inside them by bulkifying: no queries or DML in loops, using sets and maps, one trigger per object with a handler, and moving heavy processing to Queueable or Batch Apex."

Then offer to walk through the before and after example above.
