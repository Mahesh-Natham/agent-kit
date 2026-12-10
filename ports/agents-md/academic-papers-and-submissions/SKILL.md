---
name: academic-papers-and-submissions
description: Use when writing IEEE journal/conference papers, completing graduate engineering course projects or MATLAB/control-theory assignments, populating answers in-place into an instructor .docx, or building step-by-step study reference guides.
metadata:
  category: workflow
  triggers: ieee paper, conference paper, journal paper, coursework, quiz solutions, study guide, matlab live script, final_submission
---

# Academic Papers, Engineering Projects & In-Place Submissions Craft (Living Skill)

> **Purpose:** Deliver publication-grade IEEE papers and rubric-compliant academic submissions on the **first attempt** by matching journal rigor, honoring original `.docx` formatting when editing in-place, running MATLAB/Python live for verified plots, and always separating final files cleanly.
> **Continuous Improvement:** Future academic/research sessions refine citation workflows and discipline templates here.

---

## Step 1: Upfront Intake Questions (Ask Before Drafting)
1. **Submission Mode:**
   - **Mode A — IEEE Transactions / Conference Paper** (journal-grade rigor first, transferable to conference)
   - **Mode B — Course Term Project Suite** (formal report with strict page limit + MATLAB/Simulink code + plots + presentation + separate technical explanation guide)
   - **Mode C — In-Place Quiz / Homework `.docx`** (populate answers directly into instructor's template + separate step-by-step study guide)
2. **Formatting & Constraints:** Strict page limit (e.g., max 10 pages), exact template/font preservation, author/affiliation placeholders (never invent fake author names), and which hardware results are placeholders vs. live simulation.

---

## Step 2: Proven Modes & Non-Negotiable Quality Standards

### Mode A: IEEE Journal-First Papers
*Distilled from Mahesh's direct critique of rough conference drafts:*
- **Think Like an IEEE Transactions Reviewer — Never "Basic Conference-Lite":**
  - **Never** invent placeholder author names or insert informal safety/warning clip-art (e.g., danger board graphics) into an IEEE manuscript.
  - Ensure strong, defensible novelty, deep literature synthesis (use `scientific-literature` / OpenAlex / arXiv verified citations), crisp academic prose with low AI-pattern fingerprint (`avoid-ai-writing`), and explicit distinction between verified simulation data and **clearly marked hardware-result placeholders**.
  - Deliver aligned `.pdf`, `.docx`, `.tex`, `.bib`, `.typ`, and `.md` outputs.

### Mode B: Full Term Project Deliverables (`Reports/` + `Final_Submission/`)
*Distilled from `ECE 560` project workflows:*
- **Two-Doc Rule:** Always deliver BOTH:
  1. The **Formal Submission Report** (strictly under any syllabus page cap, e.g., 9 pages under a 10-page limit, with clean TOC, embedded verified plots, and rubric tables), **and**
  2. A separate **Detailed Technical Reference & Step-by-Step Explanation Guide** explaining *what was done, why each step was chosen, and full mathematical derivations* for future recall.
- **Execute Live:** Actually run MATLAB/Simulink/Python scripts on the local machine to produce real plots and verified metrics — never fabricate chart numbers.

### Mode C: In-Place Instructor `.docx` Submissions
*Distilled from `Third Quiz` submission refinement:*
- **Backup First, Then Match Original Format 1:1:**
  - Save a pristine backup of the original `.docx` before editing.
  - **Never** inject unrequested custom navy headings, colored callout boxes, or foreign fonts into an instructor's Word template. Inherit the document's **native theme font** (e.g., `Aptos`), automatic black text, original spacing, and native Word highlighter (`WD_COLOR_INDEX.YELLOW`) where highlighting is requested.
  - Insert answers, derivations, MATLAB code, and live-generated plots cleanly in-place under each question, and organize deliverables into a dedicated `Final_Submission/` folder.
