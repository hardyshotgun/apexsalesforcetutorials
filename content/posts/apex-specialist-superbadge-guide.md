---
title: "Apex Specialist Superbadge: a step-by-step study guide"
description: What each Apex Specialist challenge tests, the Apex concepts you need, common reasons the checker fails, and a video walkthrough for every step.
date: 2026-11-27
order: 1
category: Superbadges
tags: Superbadges, Apex, Triggers, Callouts, Testing
videos: HGTCAcDPKck, WUvhHgrOMqY, SYSLgRdRk4g, Ng-Qfb4EVIY
---

The Apex Specialist Superbadge is one of the best ways to prove you can write production-style Apex. It covers triggers, bulkification, callouts, async Apex, scheduling and testing in one business scenario.

This guide explains what each step tests and what to study first. It does not hand you the answers. Trailhead's honor code asks you to do the work yourself, and the understanding is what you need in interviews. For a full walkthrough, watch the [Apex Specialist path](/paths/apex-specialist-superbadge/).

## Before you start

Make sure you are comfortable with:

- **Apex triggers and handler classes:** see [governor limits explained](/blog/governor-limits-explained/)
- **Maps and sets** for bulk processing
- **HTTP callouts** and JSON parsing
- **Queueable and Schedulable Apex:** see [@future vs Queueable vs Batch](/blog/future-vs-queueable-vs-batch-apex/)
- **Test classes**, `HttpCalloutMock` and `Test.startTest()`

**Use a new org.** The superbadge expects a clean org with its package installed. Reusing an old Trailhead playground is the most common cause of confusing checker errors.

{{video:HGTCAcDPKck}}

## Step by step

### 1. Set up the development org

Create a fresh org, install the unmanaged package from the superbadge page, and update the page layouts as instructed. Check that the package installed fully before moving on.

### 2. Credential security quiz

A short quiz on handling credentials safely. It unlocks the build steps. The topic matters in real projects too: see our [connected app security checklist](/blog/connected-app-security-checklist/).

### 3. Automate record creation

**What it tests:** when certain maintenance requests are closed, your trigger creates the next routine maintenance request automatically, with a due date calculated from the related equipment.

**Concepts:** after-update triggers, checking old vs new values with `Trigger.oldMap`, aggregate or grouped queries, and building records in a list for one DML.

**Common failures:**

- Querying inside the loop. The checker tests in bulk.
- Creating a new request when the record was already closed. Compare the old status to the new status.
- Forgetting to copy the related equipment items to the new request.

{{video:WUvhHgrOMqY}}

### 4. Synchronize with an external system

**What it tests:** call an external warehouse service, parse the JSON response and upsert equipment records.

**Concepts:** `HttpRequest`, `HttpResponse`, `JSON.deserializeUntyped`, upsert with an external Id, and running the callout from Queueable with `Database.AllowsCallouts`.

**Common failures:** mapping JSON fields to the wrong Salesforce fields, and upserting on the wrong key.

{{video:SYSLgRdRk4g}}

### 5. Schedule synchronization

Implement `Schedulable` so the sync runs nightly, and schedule it with the exact job name and time the instructions ask for. The checker looks for exact names.

### 6. Test automation logic

Write tests for the trigger: one record, many records (bulk), and records that should **not** create a follow-up. Assert on the results. Coverage alone is not enough.

### 7. Test callout logic

Implement `HttpCalloutMock` to return a fake response, register it with `Test.setMock()`, and assert the records were upserted.

{{video:Ng-Qfb4EVIY}}

### 8. Test scheduling logic

Schedule the job inside `Test.startTest()` and `Test.stopTest()` and assert that it was queued, for example by querying `CronTrigger`.

## Tips that save hours

- **Read every requirement twice.** Most failures come from a field or class name that does not match the instructions exactly.
- **Run all tests before checking a challenge.** The checker reruns them.
- **Keep the trigger thin.** Put the logic in a helper class. It is easier to test and it is what interviewers expect.
- **Use the debug log.** If the checker fails, reproduce the scenario by hand and read the log.

## After you finish

Add the superbadge to your Trailhead profile and LinkedIn, and be ready to explain your design in an interview. "Walk me through a trigger you wrote" is a common question, and this superbadge gives you a full answer.
