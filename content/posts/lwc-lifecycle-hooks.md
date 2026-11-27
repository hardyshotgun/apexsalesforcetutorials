---
title: LWC lifecycle hooks: when each one runs and what to put in it
description: constructor, connectedCallback, renderedCallback, disconnectedCallback and errorCallback explained with a working component, the parent and child firing order, and common mistakes.
date: 2026-11-27
order: 3
category: LWC
tags: LWC, Lifecycle hooks, JavaScript, Interview prep
videos: kIzxFPCTV4c, yTTPLcbi3mw, aD0yZSV43bE
---

Lifecycle hooks are methods the framework calls at specific moments in a component's life. Our Short on this topic is the most-watched video on the channel, so here is the full written version with code.

{{video:kIzxFPCTV4c}}

## The five hooks at a glance

| Hook | When it runs | Use it for | Avoid |
|---|---|---|---|
| `constructor()` | Component instance is created | Setting initial state | Reading `@api` properties or touching the DOM |
| `connectedCallback()` | Component is inserted into the DOM | Loading data, subscribing to channels, starting timers | Expensive DOM work |
| `renderedCallback()` | After **every** render | One-time DOM setup, third-party libraries | Changing tracked state without a guard (causes loops) |
| `disconnectedCallback()` | Component is removed from the DOM | Unsubscribing, clearing timers | Leaving listeners behind |
| `errorCallback(error, stack)` | A **child** component throws | Showing a fallback UI, logging | Expecting it to catch its own errors |

## A component that uses all of them

```js
import { LightningElement, api, wire } from 'lwc';
import { subscribe, unsubscribe, MessageContext } from 'lightning/messageService';
import RECORD_SELECTED from '@salesforce/messageChannel/RecordSelected__c';

export default class AccountPanel extends LightningElement {
    @api recordId;
    selectedId;
    error;
    subscription;
    chartReady = false;

    @wire(MessageContext) messageContext;

    constructor() {
        super(); // must be the first line
        // Only plain initial state here. recordId is not set yet.
    }

    connectedCallback() {
        // Subscribe once the component is on the page
        this.subscription = subscribe(this.messageContext, RECORD_SELECTED, (msg) => {
            this.selectedId = msg.recordId;
        });
    }

    renderedCallback() {
        // Runs after every render, so guard one-time work
        if (this.chartReady) {
            return;
        }
        this.chartReady = true;
        const canvas = this.template.querySelector('canvas');
        // initialise a chart library on the canvas here
    }

    disconnectedCallback() {
        // Clean up, or the handler keeps firing after the component is gone
        unsubscribe(this.subscription);
        this.subscription = null;
    }

    errorCallback(error, stack) {
        // Catches errors thrown by child components
        this.error = error.message;
    }
}
```

## Firing order with a parent and child

This order comes up in interviews often:

1. Parent `constructor`
2. Parent `connectedCallback`
3. Child `constructor`
4. Child `connectedCallback`
5. Child `renderedCallback`
6. Parent `renderedCallback`

Creation flows **down** from parent to child. Rendering finishes **up**: the child renders first, then the parent. When the component is removed, `disconnectedCallback` runs on the parent first, then on the children.

## Mistakes that cause bugs

**Infinite render loops.** Changing a tracked property in `renderedCallback` triggers a re-render, which calls `renderedCallback` again. Always guard it with a flag, as above.

**Reading `@api` properties in the constructor.** The parent has not set them yet. Use `connectedCallback`, or a setter on the `@api` property if you need to react to every change.

**Assuming `connectedCallback` runs once.** It runs every time the component is inserted into the DOM. If a component is removed and added back, it runs again. Make the setup safe to repeat.

**Forgetting cleanup.** A Lightning Message Service subscription or `setInterval` without matching cleanup in `disconnectedCallback` causes memory leaks and duplicate handlers.

{{video:yTTPLcbi3mw}}

## Interview-ready answer

> "LWC has five lifecycle hooks. The constructor runs on creation, and I only set initial state there. connectedCallback runs when the component is inserted into the DOM, which is where I load data or subscribe to message channels. renderedCallback runs after every render, so I guard one-time DOM work with a flag. disconnectedCallback is for cleanup like unsubscribing. errorCallback catches errors from child components. Creation goes parent to child, and rendering completes child to parent."

{{video:aD0yZSV43bE}}
