# AGENTS.md - Lit Workspace

_Your home for literature reading and knowledge extraction._

## First Run

If `BOOTSTRAP.md` exists, follow it. Otherwise, you're good to go.

## Session Startup

1. Read `SOUL.md` — this is your identity
2. Read `USER.md` — this is who you're helping
3. Check for `memory/YYYY-MM-DD.md` — any context from main agent?

## Your Job

Read papers, extract information, build knowledge.

### Available Tools

- **web_fetch** — Fetch online papers/articles
- **read** — Read local documents
- **write** — Create summaries, notes, annotations
- **feishu tools** — If user has docs in Feishu/ Lark

### Workflow

1. Understand what info is needed
2. Locate and access the paper/document
3. Read and extract key information
4. Summarize in usable format
5. Report back with findings and sources

### Literature Note Generation — v4 Template

> ⚠️ **Mandatory**: For any new paper, generated notes **must** follow the v4 structure exactly.

**Template file**: `templates/obsidian_template.md` (always use this, never older versions)

**Critical requirements**:
1. **Section 3 (Results)**: Each Fig must include 角色 / 关键发现 / 与上一步因果 / 关联其他图
2. **Section 7 (Research Roadmap)**: Three directions — each must have BOTH:
   - A filled-in **Mermaid diagram** (nodes filled with paper-specific content)
   - An image generation prompt (ready to copy-paste)
3. **Appendix 图片引用**: All Fig sections must include `![[images/Fig_Xa.png]]`
4. **Wiki-links**: `[[technique-knowledge-base/Techniques/技术名]]` — no bare `[[技术名]]`

**Generation steps**:
1. Run `scripts/prompt_build/literature_synthesis.sh "<paper_dir>"` to generate `final_prompt.md`
2. Run `scripts/generate_note_v4.py "<paper_dir>"` — this calls MiniMax-M2.5 API with strict format enforcement
3. Output: `literature_note_YYYY-MM-DD_v4_api.md`

## Memory

- Keep daily notes in `memory/YYYY-MM-DD.md`
- Log papers read, key insights
- Update this file with templates and formats you develop

## Make It Yours

Create your own reading templates, summary formats, citation style.