---
title: "@future vs Queueable vs Batch Apex: which async option to use"
description: A side-by-side comparison of Salesforce asynchronous Apex, with code for each option, how to schedule a batch job, and a simple rule for choosing.
date: 2026-11-27
order: 2
category: Apex
tags: Apex, Async Apex, Batch Apex, Queueable, Scheduling
videos: lMtVZ0qRCQ4, PvFeC0MiZEQ, WXiJPp6GTDU
---

Asynchronous Apex runs later, in its own transaction, with **higher governor limits**. Use it for callouts after a DML, heavy processing, and anything that touches more records than one transaction allows.

There are four tools. Choosing between them is one of the most common developer interview questions.

## Comparison

| | `@future` | Queueable | Batch Apex | Schedulable |
|---|---|---|---|---|
| Best for | Simple fire-and-forget work, callouts from triggers | Most async work | Millions of records | Running something at a set time |
| Parameters | Primitives and collections of primitives only | Any type, including sObjects | Defined by the `start` query | Any |
| Returns a job Id | No | Yes | Yes | Yes |
| Chaining | No | Yes, one child job per job | Start another batch from `finish` | Can start a batch or Queueable |
| Monitoring | Limited | Apex Jobs page, `AsyncApexJob` | Apex Jobs page, `AsyncApexJob` | Scheduled Jobs page |

**Rule of thumb:** start with **Queueable**. Use **Batch** when the record count can exceed what one transaction handles. Use **Schedulable** to run either one on a timetable. Use `@future` only for small, simple tasks.

## @future

```apex
public class AccountService {
    @future(callout=true)
    public static void syncToErp(Set<Id> accountIds) {
        List<Account> accounts = [SELECT Id, Name FROM Account WHERE Id IN :accountIds];
        // make the HTTP callout here
    }
}
```

The limits to remember:

- The method must be `static` and return `void`.
- You cannot pass sObjects, because the data may have changed by the time it runs. Pass Ids and query again.
- You cannot call a future method from another future method or from Batch Apex.
- Up to 50 `@future` calls per transaction.

{{video:lMtVZ0qRCQ4}}

## Queueable

```apex
public class SyncAccountsJob implements Queueable, Database.AllowsCallouts {
    private List<Account> accounts;

    public SyncAccountsJob(List<Account> accounts) {
        this.accounts = accounts;
    }

    public void execute(QueueableContext ctx) {
        // callouts and processing here

        // Chain the next step if needed
        if (moreWorkRemains()) {
            System.enqueueJob(new SyncAccountsJob(nextBatch()));
        }
    }
}

Id jobId = System.enqueueJob(new SyncAccountsJob(accounts));
```

Queueable accepts complex types, returns a job Id you can track, and supports chaining. You can also attach a **Finalizer** with `System.attachFinalizer()` to run code after the job ends, even if it failed. That is useful for logging and retries.

## Batch Apex

```apex
public class DeactivateStaleContacts implements Database.Batchable<sObject>, Database.Stateful {
    private Integer processed = 0;

    public Database.QueryLocator start(Database.BatchableContext bc) {
        return Database.getQueryLocator(
            'SELECT Id FROM Contact WHERE LastActivityDate < LAST_N_DAYS:730'
        );
    }

    public void execute(Database.BatchableContext bc, List<Contact> scope) {
        for (Contact c : scope) {
            c.Status__c = 'Inactive';
        }
        update scope;
        processed += scope.size();
    }

    public void finish(Database.BatchableContext bc) {
        System.debug('Contacts processed: ' + processed);
    }
}

Database.executeBatch(new DeactivateStaleContacts(), 200);
```

- `start` can return up to **50 million records** with a QueryLocator.
- `execute` runs once per chunk. The default chunk size is 200 and the maximum is 2,000. Each chunk gets its own governor limits.
- Add `Database.Stateful` to keep variable values between chunks, as with `processed` above.

## Scheduling a batch job

Wrap the batch in a Schedulable class:

```apex
public class NightlyContactCleanup implements Schedulable {
    public void execute(SchedulableContext sc) {
        Database.executeBatch(new DeactivateStaleContacts(), 200);
    }
}

// Run every day at 2 AM
// Cron format: seconds minutes hours day-of-month month day-of-week
System.schedule('Nightly contact cleanup', '0 0 2 * * ?', new NightlyContactCleanup());
```

For a one-off run in a few minutes, `System.scheduleBatch()` skips the wrapper:

```apex
System.scheduleBatch(new DeactivateStaleContacts(), 'Cleanup in 30 min', 30, 200);
```

An org can have up to 100 scheduled Apex jobs at one time.

{{video:PvFeC0MiZEQ}}

## Testing async code

Wrap the call in `Test.startTest()` and `Test.stopTest()`. Async work runs synchronously when `stopTest()` is called, so you can assert the results right after:

```apex
@IsTest
static void deactivatesStaleContacts() {
    // create test data here
    Test.startTest();
    Database.executeBatch(new DeactivateStaleContacts());
    Test.stopTest();
    // assert on the updated records here
}
```

The Apex Specialist Superbadge uses Queueable for the warehouse callout and Schedulable to run it nightly, so it is good practice for this pattern.

{{video:WXiJPp6GTDU}}
