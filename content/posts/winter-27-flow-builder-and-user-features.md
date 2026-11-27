---
title: Winter '27 for admins: the Flow Builder changes to test first
description: Flow Test Mode, bulk screen flows from list views, reactive formulas and new decision splits. What changed in Winter '27, how each feature works, and what to tell your users.
date: 2026-11-27
order: 9
category: Release notes
tags: Winter '27, Flow, Admin, Release notes
videos: hLxgJjCMcr0
---

Winter '27 finished rolling out to production orgs in early October. Most of the admin changes are in Flow Builder. This guide covers the Flow features worth testing in a sandbox this month, the settings that are off by default, and the user-facing changes to announce.

> **Where this comes from:** the feature details below are drawn from Salesforce Ben's Winter '27 coverage by Christine Marshall ([12 features to share with your team](https://www.salesforceben.com/salesforce-winter-27-is-live-12-features-to-share-with-your-team/) and [10 features to share with your users](https://www.salesforceben.com/salesforce-winter-27-is-live-10-features-to-share-with-your-users/)) and the Salesforce release notes. The explanations and recommendations are ours.

## Flow Test Mode (beta)

Debug mode told you what happened on one run. Flow Test Mode lets you save a run as a **test scenario**, add **assertions** about the expected result, and rerun the scenario after every change.

The feature that matters most for integration flows is **Use Mock Output**. It simulates a callout response, so you can test a flow that calls an external system without a live endpoint. Before this, many teams skipped flow tests entirely because the endpoint was not available in the sandbox.

How to start:

1. Turn it on in **Setup > Process Automation Settings**.
2. Pick one record-triggered flow that has caused a production issue before.
3. Save two scenarios: the happy path and the case that broke last time.
4. Rerun both before every deployment.

It is a beta, so try it in a sandbox first.

## Bulk screen flows from list views

Screen flows launched from a Quick Action on a list view or related list can now receive **every selected record**, not only one.

The setup is easy to get wrong, so check it:

- Create a **text collection** variable named exactly `ids` (lowercase).
- Mark it **Available for input**.
- Salesforce fills it with the Ids of the selected records.

Inside the flow, use a Get Records element with `Id IN {!ids}` to load the records, then loop or use a collection update.

## Reactive formulas on screens

Conditional visibility rules can now evaluate **formulas that reference other components on the same screen**. You can show a "Reason for discount" field only when the discount entered above is over 20%, without a second screen.

This change reduces screen count in most guided flows. It is also the change most likely to come up in Flow interview questions this year.

{{video:hLxgJjCMcr0}}

## Safer saves and clearer branching

**Save-time checks.** Flow Builder now warns you when you save if:

- a Create Records element does not set a required field, or
- a value could exceed the target field's character limit.

Existing flows are not flagged if a field becomes required later, so do not treat a clean save as a full audit.

**Two new split types** replace many nested Decision elements:

| Split | What it does | Limitation |
|---|---|---|
| Split by Field Value | One branch per field or variable value, plus a default. Picklist branches are named for you. | One branch cannot hold several values. |
| Split by Date | Branches on whether the flow runs on, before, after or between dates you set. | Compares to the current date only, not a date on the record. |

## Tools for large flows

- **Unused resources filter** finds elements and resources nothing references, and ones without a description.
- **Element grouping** lets you label and collapse sections of the canvas.
- **Edit History** shows a save timeline and can restore a previous version.
- **Keyboard shortcuts** for moving around the canvas and copy and paste.

Element grouping and Edit History are rolling out gradually, so your org may not have them yet.

## Security and sharing settings to review

**Run flows in user context.** Screen and autolaunched flows have a new run option, *User Context, Enforces User Permissions*. The flow then respects the running user's object and field access. Use it for any flow exposed to a broad user group where you previously relied on the flow running in system context.

**Keep manual shares on owner change.** A new org-wide setting keeps manual shares when a record's owner changes. It is **off by default**. If users complain that access disappears after reassignment, this is the fix.

**Field history on the User object.** Field history tracking is now generally available for up to 20 User fields. Enable it in Setup. The UI may still show a beta label.

**Profile filtering is enforced.** Users now see only their own profile name unless they have *View All Profiles*. Check any report or component that displayed profile names to non-admins.

## Changes to announce to users

These need little or no setup, so tell users before they notice them:

- **Report record preview (beta).** Click the eye icon in a Lightning report to open record details in a side panel without leaving the report.
- **Follow from the highlights panel.** A Follow button now sits in the Dynamic Highlights Panel at the top of record pages.
- **Case attachments inline.** Up to three attachments show as tiles under the case description, with a link to the rest.
- **AI writing tools for case comments.** Agents can Polish, Expand, Summarize or Refine a comment. The agent still decides what gets sent.
- **List view inline edit.** Two new options in User Interface Settings allow inline edit of fields not on the layout and across record types. Both are off by default.

## What was removed

**Flow Tags** were pulled from Winter '27 because Salesforce said the feature was not ready yet. If you planned to use them for flow governance, keep your current naming convention for now.

## A one-week test plan

1. **Day 1:** Enable Flow Test Mode in a sandbox. Write scenarios for your two riskiest flows.
2. **Day 2:** Replace one nested Decision with Split by Field Value.
3. **Day 3:** Rebuild one multi-screen flow with reactive formulas.
4. **Day 4:** Review flows that should run in user context.
5. **Day 5:** Decide on the manual-share and inline-edit settings, then send users a short release note.
