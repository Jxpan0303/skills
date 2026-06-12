---
name: literature-incremental-update
description: Incrementally update a research literature knowledge base from newly downloaded papers. Use when the user says "启动文献增量更新流程", asks to update or classify new literature/PDFs, wants an Excel literature knowledge base with ideas/innovations, or wants EndNote RIS output from newly added papers.
---

# Literature Incremental Update

## Purpose

Maintain the user's literature workflow as two linked systems:

- Excel = research knowledge base, reading notes, idea bank, writing material.
- EndNote = citation manager, Word references, journal bibliography styles.

Default trigger phrase: `启动文献增量更新流程`.

## Default Paths

Use these defaults unless the user gives project-specific paths:

- Inbox for new papers: `E:\00_文献待分类`
- Main knowledge base: `E:\02_文献库\文献知识库.xlsx`
- Project-specific library root: infer from the user's project, for example `E:\01_项目\爱德华项目`
- Working/output folder: `D:\codex_ai\outputs\literature_incremental_update\<date-or-project-slug>`

Never move, rename, or delete user files during the first pass. Produce a move/rename plan and ask for confirmation before changing the E drive.

## Workflow

1. Discover inputs:
   - Locate the existing Excel knowledge base if present.
   - Scan only the inbox or user-specified project folder.
   - Prefer incremental processing: only files whose DOI/title/hash is not already in the knowledge base are new.

2. Extract metadata:
   - Use `scripts/scan_new_literature.py` for a first pass over PDFs and common document files.
   - Extract path, file name, size, modified time, SHA-256, PDF page count, metadata title, DOI, and front-page text.
   - If a PDF is locked, malformed, or unreadable, keep the row and mark `提取状态=需人工确认`.

3. Deduplicate:
   - Match by DOI first.
   - If DOI is missing, match normalized title.
   - If title is weak, match file SHA-256.
   - Mark same-title/different-file cases as `疑似重复`, not as new confirmed papers.

4. Classify:
   - Use the taxonomy in `references/taxonomy.md`.
   - Include at least `一级分类`, `二级分类`, `关键词`, `研究类型`, and `EndNote分组`.
   - For project work, also include `与我项目的关系`.
   - Before assigning any category, verify the paper's study design from the abstract/methods, not from title keywords alone. First identify: `研究对象`, `研究类型`, `方法/模型`, and main endpoint.
   - Do not classify a paper as `CFD / 血流动力学 / 仿真` merely because the title contains hemodynamic, gradient, flow, model, or outcome words. Classify as simulation only when the paper actually uses computational models such as CFD, finite element analysis, bench models, or numerical simulation.
   - If the abstract contains signals such as `patients`, `registry`, `retrospective`, `prospective`, `CT`, `echocardiography`, `follow-up`, `odds ratio`, `hazard ratio`, `clinical outcome`, `death`, or `stroke`, treat it as a clinical/observational study unless the methods clearly say it is a simulation study.
   - If title keywords and methods disagree, trust the abstract/methods. If evidence is insufficient, write `需阅读全文确认研究类型` instead of guessing.
   - For SAPIEN 3 / balloon-expandable TAVR papers, specifically check whether the paper is about clinical CT alignment, coronary access, hemodynamic outcomes, device technique, or simulation, because these categories are easy to confuse.

5. Summarize paper value:
   - Fill `主要创新点` with the paper's actual novelty, not a generic topic sentence.
   - Fill `可借鉴idea` with how the user can reuse the idea in research, figures, methods, discussion, or grant/paper framing.
   - Fill `可用于论文部分` with one or more of: `Introduction`, `Methods`, `Results`, `Discussion`, `Limitations`, `Background`, `Figure idea`.
   - Fill `主要结论` with concrete study findings, not vague causal language. Name the studied comparison, measurement, endpoint, or observed direction when available.
   - For `主要创新点`, `主要结论`, and `可借鉴idea`, explicitly start from the research background or problem being improved. Preferred logic: `在/针对<背景或问题>，本文通过<方法>，根据<依据>，调整/发现<变量或现象>，从而改善/影响<临床或技术问题>`.
   - Avoid generic conclusions such as `生物瓣与原生瓣交界关系可能影响瓣膜功能与冠脉灌注。`
   - Prefer specific conclusions such as `该研究比较外科瓣和经导管瓣植入后与原生主动脉瓣交界的对齐情况，指出交界错位会改变瓣叶开放形态，并可能造成冠脉开口遮挡或冠脉充盈受限；因此术后瓣膜功能评估应同时关注交界方向和冠脉开口关系。`
   - If text extraction is insufficient, write `需阅读全文确认` rather than inventing details.

6. Update outputs:
   - Update or create the Excel knowledge base using the Spreadsheets skill.
   - Append only new records; do not rewrite existing notes unless the user asks.
   - Generate `EndNote_import.ris` for new confirmed papers using `scripts/write_endnote_ris.py`.
   - Include suggested naming/folder columns in the main Excel table when helpful, but do not create a separate `移动重命名建议` sheet unless the user explicitly asks for a move plan.

7. Verify:
   - Check that row count increased only by the number of true new papers.
   - Check no duplicate DOI/title rows were silently added.
   - Render or inspect key workbook ranges.
   - Confirm RIS contains only new records unless the user requests a full export.

## Excel Schema

The main workbook should include a primary sheet named `文献知识库` with these columns:

```text
文献ID
文件名
当前路径
建议命名
题名
作者
年份
期刊
DOI
研究类型
一级分类
二级分类
关键词
研究对象
方法/模型
主要结论
主要创新点
可借鉴idea
可用于论文部分
与我项目的关系
重要程度
是否已导入EndNote
EndNote分组
备注
最后更新时间
```

Recommended supporting sheets:

- `新增记录`: papers added in the current run.
- `疑似重复`: DOI/title/hash conflicts.
- `待人工确认`: unreadable PDFs, weak metadata, or uncertain classification.
- `分类规则`: taxonomy used for the run.

Do not display `文件指纹/hash` or `阅读状态/是否已读` columns in the user-facing workbook unless the user explicitly requests them. Use file hash internally for deduplication only.

## Naming Rules

Suggested file name format:

```text
<Year>_<FirstAuthor>_<ShortTitle>_<Topic>.pdf
```

Keep names concise and ASCII-friendly where possible. Do not rename files automatically without user confirmation.

## EndNote RIS Rules

Generate RIS for new confirmed records only. Use:

- `TY  - JOUR` for journal articles by default.
- `TI  - <title>`
- `AU  - <author>` one line per author when available.
- `PY  - <year>`
- `JO  - <journal>`
- `DO  - <doi>`
- `KW  - <classification or keyword>`
- `N1  - <project relevance or idea summary>`
- `L1  - file:///<absolute pdf path>` when a local PDF path exists.
- `ER  -` record terminator.

Do not claim RIS import into EndNote succeeded unless the user imports it or a callable EndNote/desktop automation path is explicitly used.

## Safety Rules

- Do not move/delete/rename on the first pass.
- Treat company-locked or malformed files as normal: keep a row with extraction status and manual-review flag.
- Do not reprocess the entire library when the user asks for incremental update; compare against the existing Excel first.
- Do not overwrite the existing knowledge base without creating a timestamped backup or writing an updated copy for review.
- If the user asks to execute the move plan, require explicit confirmation and verify paths stay within the intended library/project folder.
