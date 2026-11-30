# Turvleto Telegram Bot

Repository scaffold for the Telegram publishing and operations bot used by the «Тур в Лето» project.

## Repository status

This repository was empty at the time of initialization. No executable bot implementation, deployment workflow, Telegram API integration, or configured runtime was present.

This README is a planning baseline only. It does not claim that a bot is running or connected to Telegram.

## Intended responsibilities

- Prepare Telegram-ready posts from approved Turvleto Content Engine drafts.
- Support channel/group routing only through explicitly configured chat IDs.
- Keep editorial approval separate from delivery.
- Record message IDs, delivery status, timestamps, and API errors.
- Support dry-run mode that never calls Telegram send endpoints.
- Avoid duplicating posts on retries by using an idempotency/delivery ledger.

## Recommended architecture

1. Content input: approved draft JSON or an explicitly supplied post.
2. Validation: required text, source/approval status, destination allowlist, media validation.
3. Preview: render exact text and destination; require owner approval.
4. Delivery: Telegram Bot API using a token stored only in GitHub Actions Secrets or runtime secrets.
5. Audit: persist delivery result and Telegram message ID; never log bot token.
6. Recovery: retry transient errors with backoff, but do not resend when delivery outcome is ambiguous until reconciled.

## Safety rules

- Never commit bot tokens, private chat IDs, .env files, or webhook secrets.
- Do not publish a draft unless it is explicitly approved.
- Do not infer destination from a free-form prompt; use a destination allowlist.
- Do not automatically publish AI-generated news without human factual review.
- Keep dry-run as the default until a live integration test is explicitly approved.
- Do not send messages to user groups or channels as part of CI tests.

## Suggested implementation sequence

1. Add typed configuration and environment validation.
2. Add content schema validation and dry-run preview.
3. Add Telegram API client with timeout and bounded retries.
4. Add idempotency ledger and delivery audit.
5. Add mocked unit tests for success, 400/401/429/5xx, timeout, and ambiguous delivery.
6. Add a manual-only GitHub Actions workflow.
7. Add live publishing only after an explicit approval gate and verified destination allowlist.

## Non-goals for the first version

- No autonomous publishing schedule.
- No arbitrary group messaging.
- No access to Telegram user accounts.
- No wallet, payment, or trading functionality.
