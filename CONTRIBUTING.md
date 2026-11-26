# Contributing

Own executable code and configuration use GPL-3.0-or-later. Review provenance,
licensing, dependencies and system effects before adapting prototype code.
Keep third-party notices and resource licensing explicit.

Edition policy belongs here; reusable build orchestration belongs in Builder,
and desktop/profile behavior belongs in DE. Do not maintain a second build
pipeline or an edition-specific implementation of desktop isolation.

Use small complete commits with an English subject, two substantive English
paragraphs and `Co-Authored-By: Codex <noreply@openai.com>` for Codex-created work.
Prefer underscores in Markdown filenames. The local content policy and hooks
must remain outside the public tree; never commit their private word list.

Validate affected inputs and run the stage-specific ordinary acceptance.
Report source-only, container, native VM and physical-device evidence separately.
Do not rebuild unrelated compatibility engines or change IDE source here.
