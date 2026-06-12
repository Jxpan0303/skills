---
name: writing-outline
description: Extract and package the writing logic of academic papers into reusable study artifacts. Use when the user asks to analyze a paper's writing structure, article logic, "写作思路", "文章思路", "论文框架", "how this paper is written", or wants the same framework applied to another PDF, manuscript, article screenshot, or literature note. Produces a Word writing-outline note and, when useful, a PNG/SVG flowchart even when the paper's section headings differ from IMRaD.
---

# Writing Outline

## Goal

Turn a paper into two reusable artifacts:

- A Word `.docx` note that explains the paper's writing logic, not just its content.
- A PNG/SVG flowchart that shows the argument path and branching logic.

Default to Chinese output when the user writes in Chinese.

## Core Principle

Map the paper by rhetorical function, not by literal headings. If section titles differ, infer their role:

- Introduction: why the problem matters; what existing strategy/knowledge is insufficient; what new question or target is proposed.
- Methods: population/materials, definitions, measurements, comparisons/simulations, endpoints/risk categories, statistics.
- Results: the layered evidence chain, not every numeric result.
- Discussion: why the Results happened, why they matter, and how they translate into clinical/scientific significance.
- Limitations: what the study design cannot prove.
- Critical appraisal: the reader's own strongest critique, separate from the authors' limitations.
- Conclusion: the final claim and how it changes the framing of the problem.

## Workflow

1. Ingest the paper and any user notes.
   - For PDFs, extract title, abstract, headings, methods, results, discussion, limitations, conclusion, figures/central illustration, and key tables.
   - For screenshots/handwritten notes, visually read them and cross-check against the paper.
   - If extraction fails, use available screenshots or ask for the missing paper page only when necessary.

2. Identify the "one-sentence core".
   - Format: "This paper is not merely showing X; it argues that Y is the more clinically/scientifically meaningful target because Z."
   - Keep this as the first callout in the Word note.

3. Build the functional outline.
   - Use IMRaD labels even if the paper uses different headings.
   - Under each label, explain the role of that section in the argument.
   - Use bullets for parallel points. Use numbered lists only for true sequences or procedural steps.

4. Preserve essential definitions.
   - Capture variables, thresholds, classifications, endpoints, and statistics.
   - Distinguish "definition", "measurement", "simulation/comparison", and "statistical test".

5. Explain Results as a layered evidence chain.
   - Typical order: baseline/anatomy distribution -> predictor/association -> subgroup/mechanism -> strategy comparison -> key numeric takeaway.
   - Do not flatten Results into a list of all findings.

6. Explain Discussion's purpose.
   - State whether Discussion is explaining a phenomenon, comparing with prior work, translating to clinical practice, proposing implementation, or defending limitations.
   - Avoid writing Discussion as "the authors discussed the result"; name the rhetorical job it performs.

7. Add reader critique.
   - Include one concise "论文缺陷 / Critical appraisal" section.
   - Prefer a single high-value critique that can motivate the user's future research.
   - Separate this from author-reported limitations.

8. End with a compact reusable outline.
   - Always include:
     - Introduction:
     - Methods:
     - Results:
     - Discussion:
     - Limitations:
     - Critical appraisal:
     - Conclusion:

## Word Artifact

Create a `.docx` unless the user explicitly asks for a different format. Use the Documents skill when available.

Recommended structure:

1. Title
2. One-sentence core callout
3. "适合以后复用的阅读格式"
4. Introduction
5. Methods
6. Results
7. Discussion
8. Limitations
9. 论文缺陷 / Critical appraisal
10. Conclusion
11. 对用户自己课题的借鉴, when relevant
12. 最后保留的总提纲

Formatting rules:

- Prefer bullets for parallel points.
- Avoid continuous numbering across independent sections.
- Use tables only for true comparison matrices.
- Keep the Word note readable as a study/reference document, not a polished publication.
- If LibreOffice/soffice is unavailable for render QA, structurally validate the `.docx` and disclose that visual render QA was skipped.

## Flowchart Artifact

Create a flowchart when the user wants a visual or when the paper has a clear argument path.

Default outputs:

- `.png` for Word insertion, printing, sharing, and quick review.
- `.svg` as editable/vector source.

Recommended flowchart logic:

Clinical/scientific background -> existing strategy/knowledge -> gap/problem -> causes/mechanism branches -> Results phenomenon -> proposed new target/strategy -> Methods proof path -> Results evidence chain -> Discussion purpose -> clinical/scientific implications branches -> Conclusion.

For Discussion, label the node by its job, for example:

"Discussion 的目的：解释 Results 为什么会发生，并把结果转化为临床意义。"

## Bundled Resources

- `references/note-template.md`: Word note section template and phrasing patterns.
- `scripts/flowchart_from_json.py`: Generate PNG/SVG flowcharts from a simple JSON node/edge specification.

