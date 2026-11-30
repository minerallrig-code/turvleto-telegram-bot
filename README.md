# Turvleto Telegram Bot

Repository scaffold for Telegram publishing and operations for the «Тур в Лето» project.

## Current implementation status

The current feature branch contains an offline-only post preview validator:

- Requires draft status `approved`.
- Validates non-empty text and Telegram's 4096 UTF-16 code-unit limit.
- Allows normal line breaks and tabs; rejects unsupported C0/C1 control characters.
- Requires an explicitly allowlisted destination alias.
- Produces a deterministic SHA-256 idempotency key for the destination and exact message text.
- Reports `mode: dry_run` and `send_performed: false`.

**There is no Telegram API client, no live publisher, no persistent delivery ledger, and no configured runtime in this branch.** The idempotency key is currently a preview value only; it does not itself prevent duplicate delivery. Durable duplicate protection requires a persistent ledger and reconciliation of ambiguous Telegram API outcomes.

## Intended responsibilities

- Prepare Telegram-ready posts from approved Turvleto Content Engine drafts.
- Support channel/group routing only through explicitly configured aliases.
- Keep editorial approval separate from delivery.
- Record message IDs, delivery status, timestamps, and API errors once delivery is implemented.
- Keep dry-run mode available and safe by default.
- Avoid duplicate posts on retries through a durable idempotency/delivery ledger.

## Recommended architecture

1. Content input: approved draft JSON or an explicitly supplied post.
2. Validation: required text, approval status, destination allowlist, and media validation.
3. Preview: render exact text and destination; require owner approval.
4. Delivery: Telegram Bot API using a token stored only in runtime secrets.
5. Idempotency: atomically reserve a delivery key before sending; persist the Telegram message ID and final status.
6. Recovery: retry known transient failures with bounded backoff; reconcile ambiguous outcomes before any resend.

## Safety rules

- Never commit bot tokens, private chat IDs, `.env` files, or webhook secrets.
- Do not publish a draft unless it is explicitly approved.
- Do not infer destination from a free-form prompt; use a destination allowlist.
- Do not automatically publish AI-generated news without human factual review.
- Keep dry-run as the default until a live integration test is explicitly approved.
- Do not send messages to user groups or channels as part of CI tests.

## Suggested implementation sequence

1. Add typed configuration and environment validation.
2. Keep content schema validation and dry-run preview covered by offline tests.
3. Add a Telegram API client with request timeouts and bounded retries.
4. Add a durable idempotency ledger and delivery audit.
5. Add mocked tests for success, 400/401/429/5xx, timeout, and ambiguous delivery.
6. Add a manual-only publishing workflow with explicit approval.
7. Enable live publishing only after explicit approval and verification of destination routing.

## Non-goals for the current branch

- No live Telegram publishing.
- No autonomous publishing schedule.
- No arbitrary group messaging.
- No access to Telegram user accounts.
- No wallet, payment, or trading functionality.
