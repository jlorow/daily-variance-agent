# Story: Post Report Summary to Slack Webhook

**Epic:** Slack Notification Delivery
**PRD reference:** F4

## Functional Requirements
- On report completion, post a summary (Executive Summary + Critical Alerts at minimum)
  to the configured Slack webhook.

## Story-level UX
- Message format should read as a decision-ready briefing on a phone screen
  (PRD demo: "Producer reads the Slack notification on their phone").

## Acceptance Criteria
- [ ] A completed report triggers exactly one Slack message to the configured webhook.
- [ ] Message is readable/scannable on mobile Slack.
