---
title: Connected app security after the Conga shutdown: a checklist for admins
description: Salesforce disabled Conga integrations after suspicious activity, the third integration shutdown this month. What happened, and a 10-step checklist to review the connected apps in your own org.
date: 2026-11-27
order: 7
category: Security
tags: Security, Connected apps, OAuth, Admin, Integration
videos: G7VprtgPszk, PQUw0Wn_vek, -lzkns46IBQ
---

On 26 November 2026, Salesforce disabled connections from the Conga connected app and its managed packages after detecting suspicious activity related to the app's credential store. Earlier the same month, Salesforce disabled two other integrations, GoFundMe Pro and Talent Rover, after suspicious use of access tokens.

None of these were vulnerabilities in the core Salesforce platform. They are reminders that **every connected app is a key to your org**, and that keys can leak from the vendor side.

## What happened

According to [Salesforce Ben's report](https://www.salesforceben.com/salesforce-disables-conga-integrations-after-suspicious-activity/):

- Salesforce posted on its Trust site that it disabled the Conga connected app connections and associated managed packages as a precaution.
- Salesforce described it as a security measure, not a service disruption and not a platform vulnerability.
- The integrations stay unavailable until Conga completes its security remediation and the two companies agree they can be restored safely.
- Salesforce said it will notify affected customers without undue delay if it finds unauthorized access to customer data.
- Customers with questions about Conga services should contact Conga directly.

The report does not say how many customers were affected or whether any data was accessed. Check the [Salesforce Trust site](https://trust.salesforce.com) for current status rather than relying on second-hand updates.

## Why connected apps are a target

A connected app authorizes an outside system through OAuth. The vendor stores **access tokens and refresh tokens** for each org that connects. Anyone who steals those tokens can call your org's API as the user who authorized the app, often without triggering a login alert, because no password is involved.

This is why the credential security quiz is the first step of both the Apex Specialist and Service Cloud Specialist superbadges.

{{video:G7VprtgPszk}}

## The 10-step checklist

Run this once now, then put it on a quarterly calendar.

### Inventory

1. **List every app with access.** Go to **Setup > Connected Apps OAuth Usage**. It shows each app users have authorized and how many users use it. Anything you do not recognize goes on a review list.
2. **Name an owner for each app.** Every integration needs a person who can answer what it does, what data it reads and what breaks if it is turned off. Write it down. This week, Conga customers needed exactly that answer.

### Restrict who can connect

3. **Pre-authorize instead of opening access to all users.** In **Manage Connected Apps > Edit Policies**, set *Permitted Users* to *Admin approved users are pre-authorized*, then grant access through a permission set.
4. **Review who can authorize apps you have not installed.** Check which users hold the *Approve Uninstalled Connected Apps* and *Use Any API Client* permissions. These should be rare.
5. **Use dedicated integration users.** Run each integration as its own user with the API-only Salesforce Integration license and a least-privilege permission set. Do not use an admin's account.

### Limit token damage

6. **Tighten refresh token policy.** For each app, set refresh tokens to expire after a period of inactivity instead of *valid until revoked*, where the vendor supports it.
7. **Enforce IP restrictions** for integrations that come from known server addresses.
8. **Revoke what you do not use.** From Connected Apps OAuth Usage, revoke or block apps nobody owns.

### Watch and prepare

9. **Monitor API activity.** Review Login History and the Setup Audit Trail regularly. If you have Event Monitoring, alert on API calls from unexpected IPs or unusual data volumes.
10. **Write a shutdown plan.** For each critical integration, write down what users do if Salesforce or the vendor disables it tomorrow. Document generation, CPQ and e-signature apps are the ones most teams forget.

## Talking about it in an interview

Security questions come up in admin and integration interviews. A strong answer covers three things:

- **Authentication:** how the integration authenticates (OAuth flow, named credentials, certificates).
- **Least privilege:** a dedicated integration user with only the permissions it needs.
- **Monitoring and response:** how you would detect misuse and how you would revoke access.

{{video:-lzkns46IBQ}}

## Further reading

- [Salesforce Disables Conga Integrations After 'Suspicious Activity'](https://www.salesforceben.com/salesforce-disables-conga-integrations-after-suspicious-activity/), Salesforce Ben
- [Connected App Warnings Return as Salesforce Disables Two Integrations](https://www.salesforceben.com/connected-app-warnings-return-as-salesforce-disables-two-integrations/), Salesforce Ben
- [Salesforce Trust site](https://trust.salesforce.com)
