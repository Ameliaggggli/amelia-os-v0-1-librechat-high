# Amelia OS v0.1 Deployment Guide

This repo is LibreChat with a thin Amelia OS configuration layer. It keeps v0.1 lightweight: no custom backend, no orchestration layer, no workflow-node system.

## What Was Added

- `librechat.yaml`: Amelia OS model specs for PM, Content, Product, Code Task, and Review agents.
- `.env.railway.example`: minimum Railway variables for OpenAI, Claude, optional OpenRouter, optional DeepSeek, auth, mobile sessions, and config loading.

## Fast Railway Deploy

1. Push this repo to your GitHub account as an Amelia OS LibreChat fork.
2. In Railway, create a new project from GitHub and select this repo, or use the official LibreChat Railway template and point it to this fork.
3. Add Railway services required by the official template. Railway should provision the LibreChat app plus its database services through the template flow.
4. Copy variables from `.env.railway.example` into Railway Variables.
   - If deploying this GitHub repo directly, keep `CONFIG_PATH=librechat.yaml`.
   - If using the official Railway LibreChat template, set `CONFIG_PATH=https://raw.githubusercontent.com/Ameliaggggli/amelia-os-v0-1-librechat-high/main/librechat.yaml` so the template image loads the Amelia OS agents.
5. Add real values for:
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`
   - `JWT_SECRET`
   - `JWT_REFRESH_SECRET`
   - `CREDS_KEY`
   - `CREDS_IV`
6. Optional:
   - `OPENROUTER_KEY`
   - `DEEPSEEK_API_KEY`
7. Deploy.
8. Open the Railway public URL.
9. Create your account.
10. After your account exists, set `ALLOW_REGISTRATION=false` and redeploy.

## Secret Generation

Run locally and paste the results into Railway. Never commit these values.

```bash
openssl rand -hex 32
openssl rand -hex 32
openssl rand -hex 32
openssl rand -hex 16
```

Use the 64-character values for `JWT_SECRET`, `JWT_REFRESH_SECRET`, and `CREDS_KEY`.
Use the 32-character value for `CREDS_IV`.

## Required Variables

| Variable | Status | Notes |
| --- | --- | --- |
| `OPENAI_API_KEY` | Required | Enables GPT models. |
| `ANTHROPIC_API_KEY` | Required | Enables Claude models. |
| `OPENROUTER_KEY` | Optional | Enables OpenRouter custom endpoint. |
| `DEEPSEEK_API_KEY` | Optional | Enables DeepSeek custom endpoint. |
| `CONFIG_PATH` | Required | Set to `librechat.yaml`. |
| `DOMAIN_CLIENT` | Required after URL exists | Set to Railway public URL. |
| `DOMAIN_SERVER` | Required after URL exists | Same Railway public URL. |
| `JWT_SECRET` | Required | Generate with OpenSSL. |
| `JWT_REFRESH_SECRET` | Required | Generate with OpenSSL. |
| `CREDS_KEY` | Required | Generate with OpenSSL. |
| `CREDS_IV` | Required | Generate with OpenSSL. |

## Preset Locations

LibreChat has two useful layers:

- Built-in Amelia OS model specs live in `librechat.yaml` under `modelSpecs.list`.
- User-created presets are saved from the LibreChat UI and stored in LibreChat's database.

To edit the built-in Amelia agents later:

1. Edit `librechat.yaml`.
2. Commit and push.
3. Redeploy Railway.

To duplicate or create more agents:

1. Copy one item under `modelSpecs.list`.
2. Change `name`, `label`, `description`, `model`, and `promptPrefix`.
3. Keep the prompt short and role-specific.

## Recommended Daily Workflow

1. PM Agent: organize a raw idea into priorities and a clean plan.
2. Product Agent: turn the plan into product structure, UX, positioning, or pricing.
3. Content Agent: generate hooks, posts, Xiaohongshu notes, WeChat copy, and emotional messaging.
4. Code Task Agent: prepare a precise execution prompt for Codex or Trae.
5. Send the task to Codex or Trae.
6. Review Agent: do a nightly recap and choose tomorrow's highest-leverage work.

## Low Token Usage Rules

- Use one thread per job.
- Ask for checkpoint summaries before a thread gets long.
- Do not mix strategy, copywriting, product, and coding in one long chat.
- Use Code Task Agent before sending work to coding agents.
- Paste only the files or context needed for a task.
- Save reusable context as short summaries.
- Prefer fast models for drafting and stronger models for final judgment.

## Acceptance Checklist

- Site opens from Railway public URL.
- Login works.
- GPT responds through OpenAI.
- Claude responds through Anthropic.
- Mobile browser can log in and resume a session.
- Amelia OS group appears in the model picker.
- PM, Content, Product, Code Task, and Review agents are selectable.
- No major Railway build or runtime errors.
