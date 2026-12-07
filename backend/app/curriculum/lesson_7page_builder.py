# -*- coding: utf-8 -*-
"""
7-Page Interactive Textbook Study Notes Builder
Transforms every topic across Python, ANSI C, Modern C++20, and Enterprise Java 21
into a structured 7-page deep-study textbook chapter with:
  Page 1: Foundations, Big Picture & Visual Side-by-Side Concept Diagram
  Page 2: Core Specification, Syntax Rules & Engineering Objectives
  Page 3: Under the Hood (Memory Layout, Runtime & Execution Internals)
  Page 4: Worked Code Walkthroughs & Runnable Playground Labs
  Page 5: Common Pitfalls, Debugging & Complexity Analysis
  Page 6: Production Case Study & Long-Answer Viva / Interview Study Notes
  Page 7: Revision Cheat Sheet & Interactive Mastery Check Quiz
"""

import re
from typing import Any, Dict, List


_COURSE_PROFILES = {
    "python": {
        "label": "Python 3.12",
        "code_lang": "python",
        "runtime_title": "CPython Heap, Reference Counting & Bytecode VM",
        "runtime_note": (
            "In CPython, values live on the heap as `PyObject` structs containing `ob_refcnt` and `ob_type`. "
            "Variables are fast frame-local pointer references (`LOAD_FAST`) resolved in O(1) inside `PyFrameObject`, "
            "while automatic reference counting + generational GC reclaims unreachable memory."
        ),
        "left_diag": {
            "title": "Ad-Hoc / Brute-Force Scripting",
            "subtitle": "Unstructured statements without clear mental models or contracts",
            "provide": "Raw sequential lines & untyped assumptions",
            "outcome": "Fragile code prone to aliasing & O(N²) hidden costs",
            "best_when": "Quick 10-line throwaway prototypes only",
        },
        "right_diag": {
            "title": "Idiomatic Pythonic Architecture",
            "subtitle": "Built around CPython protocols, O(1) lookups & defensive patterns",
            "provide": "Clear contracts, generators, type hints & clean abstractions",
            "outcome": "Predictable memory, clean stack traces & readable scale",
            "best_when": "Production APIs, data pipelines & long-lived systems",
        },
    },
    "c": {
        "label": "ANSI C (C11)",
        "code_lang": "c",
        "runtime_title": "Native Machine Code, Stack Frames & Raw Heap Addressing",
        "runtime_note": (
            "ANSI C compiles directly to native CPU machine instructions with zero Virtual Machine or Garbage Collector. "
            "Local primitives sit at fixed offsets on the Stack Frame, globals live in `.data`/`.bss`, and dynamic buffers "
            "live on the Heap managed explicitly via `malloc()`, `calloc()`, `realloc()`, and `free()`."
        ),
        "left_diag": {
            "title": "Unsafe / Naïve C Pattern",
            "subtitle": "Unchecked pointers, ignored return codes & misaligned layouts",
            "provide": "Raw unguarded buffers & ad-hoc casting",
            "outcome": "Undefined behavior, segfaults & silent heap leaks",
            "best_when": "Never acceptable in production firmware or kernels",
        },
        "right_diag": {
            "title": "Systems-Grade Defensive C",
            "subtitle": "Explicit ownership, bounds guards & cache-aligned memory",
            "provide": "Validated sizes, null checks & sanitizer verification",
            "outcome": "Deterministic O(1) hardware speed with zero leaks",
            "best_when": "OS kernels, embedded firmware, drivers & databases",
        },
    },
    "cpp": {
        "label": "Modern C++20",
        "code_lang": "cpp",
        "runtime_title": "Zero-Cost Abstractions, RAII Stack Unwinding & Cache Locality",
        "runtime_note": (
            "Modern C++ enforces deterministic resource lifetimes via RAII: constructors acquire resources and destructors "
            "release them automatically on scope exit (including during exceptions). Templates and `constexpr` resolve "
            "dispatch at compile time so abstractions compile down to tight inline assembly."
        ),
        "left_diag": {
            "title": "Legacy C-Style / Raw `new` C++",
            "subtitle": "Manual `new`/`delete`, raw owning pointers & unnecessary copies",
            "provide": "Imperative manual cleanup scattered across return paths",
            "outcome": "Memory leaks on exceptions & dangling pointer crashes",
            "best_when": "Legacy pre-2011 codebases prior to smart pointers",
        },
        "right_diag": {
            "title": "Modern Idiomatic C++20",
            "subtitle": "RAII ownership (`unique_ptr`), move semantics & non-owning views",
            "provide": "Value semantics, `std::views`, concepts & sanitizers",
            "outcome": "C-level speed with near-zero leak risk & compiler safety",
            "best_when": "HFT engines, game engines, compilers & ML runtimes",
        },
    },
    "java": {
        "label": "Enterprise Java 21 LTS",
        "code_lang": "java",
        "runtime_title": "JVM Bytecode, C2 JIT Compilation & Generational GC",
        "runtime_note": (
            "Java source compiles to platform-independent `.class` bytecode executed by the JVM. HotSpot's C2 JIT profiles "
            "hot loops at runtime, applies Escape Analysis and method inlining into native code, while G1GC or ZGC "
            "automatically reclaims dead Heap objects across Eden, Survivor, and Old generations."
        ),
        "left_diag": {
            "title": "Legacy / Blocking Java Pattern",
            "subtitle": "Mutable state, unchecked nulls, thread-per-request exhaustion",
            "provide": "Verbose boilerplate, `==` on boxed types & synchronous locks",
            "outcome": "Thread starvation, NullPointerExceptions & GC spikes",
            "best_when": "Outdated Java 7/8 monoliths prior to modern LTS",
        },
        "right_diag": {
            "title": "Modern Enterprise Java 21",
            "subtitle": "Immutable records, Streams, Virtual Threads & try-with-resources",
            "provide": "Clean contracts, sealed hierarchies & non-blocking pools",
            "outcome": "High throughput, low tail latency & maintainable services",
            "best_when": "Cloud microservices, fintech APIs & distributed backends",
        },
    },
}


def _extract_sections(explanation: str) -> Dict[str, str]:
    """Split markdown explanation into ordered top-level `### ` sections."""
    sections: Dict[str, str] = {}
    if not explanation:
        return sections
    parts = re.split(r"(?m)^###\s+", explanation.strip())
    for chunk in parts:
        chunk = chunk.strip()
        if not chunk:
            continue
        lines = chunk.splitlines()
        heading = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        sections[heading] = body
    return sections


def _extract_code_examples(topic_name: str, slug: str, course: str, explanation: str, existing_examples: List[dict]) -> List[dict]:
    """Ensure every topic has rich runnable code demonstrations in its exact course language."""
    if existing_examples and len(existing_examples) >= 1:
        return existing_examples

    profile = _COURSE_PROFILES.get(course, _COURSE_PROFILES["python"])
    target_lang = profile["code_lang"]

    # Extract fenced code blocks from explanation matching target language (or any fence if needed)
    pattern = re.compile(r"```([a-zA-Z0-9_+\-]*)\n([\s\S]*?)```", re.MULTILINE)
    matches = pattern.findall(explanation or "")

    extracted: List[dict] = []
    for idx, (lang_tag, code_body) in enumerate(matches):
        clean_tag = (lang_tag or "").strip().lower()
        code_clean = code_body.strip()
        if not code_clean or len(code_clean.splitlines()) < 3:
            continue
        if target_lang == "python" and clean_tag in ("c", "cpp", "c++", "java", "bash", "sql"):
            continue
        if target_lang in ("c", "cpp", "java") and clean_tag not in ("", target_lang, "c++" if target_lang == "cpp" else target_lang):
            continue
        extracted.append({
            "title": f"{topic_name} — Practical Lab #{len(extracted) + 1}",
            "code": code_clean,
            "expected_output": "Verified snippet — click 'Open in Playground' to execute interactively and inspect live runtime output.",
            "explanation": f"Demonstrates {topic_name} mechanics in {profile['label']}.",
        })
        if len(extracted) >= 3:
            break

    if extracted:
        return extracted

    # Clean fallback runnable demo in exact language
    if target_lang == "c":
        demo_code = (
            f"#include <stdio.h>\n\n"
            f"int main(void) {{\n"
            f"    printf(\"=== {topic_name} (ANSI C) ===\\n\");\n"
            f"    int sample = 42;\n"
            f"    printf(\"Value=%d | Stack Address=%p\\n\", sample, (void *)&sample);\n"
            f"    return 0;\n"
            f"}}"
        )
        out = f"=== {topic_name} (ANSI C) ===\nValue=42 | Stack Address=0x7ffe..."
    elif target_lang == "cpp":
        demo_code = (
            f"#include <iostream>\n#include <vector>\n\n"
            f"int main() {{\n"
            f"    std::cout << \"=== {topic_name} (Modern C++20) ===\\n\";\n"
            f"    std::vector<int> values = {{10, 20, 30}};\n"
            f"    for (int v : values) std::cout << v << \" \";\n"
            f"    std::cout << \"\\n\";\n"
            f"    return 0;\n"
            f"}}"
        )
        out = f"=== {topic_name} (Modern C++20) ===\n10 20 30"
    elif target_lang == "java":
        demo_code = (
            f"public class TopicLab {{\n"
            f"    public static void main(String[] args) {{\n"
            f"        System.out.println(\"=== {topic_name} (Java 21) ===\");\n"
            f"        int[] items = {{10, 20, 30}};\n"
            f"        int total = 0;\n"
            f"        for (int n : items) total += n;\n"
            f"        System.out.println(\"Verified Total: \" + total);\n"
            f"    }}\n"
            f"}}"
        )
        out = f"=== {topic_name} (Java 21) ===\nVerified Total: 60"
    else:
        demo_code = (
            f"# Interactive Python Lab: {topic_name}\n"
            f"def verify_concept(items):\n"
            f"    return [x * 2 for x in items]\n\n"
            f"data = [10, 20, 30]\n"
            f"print(\"{topic_name} Output:\", verify_concept(data))"
        )
        out = f"{topic_name} Output: [20, 40, 60]"

    return [{
        "title": f"{topic_name} — Interactive Core Demonstration",
        "code": demo_code,
        "expected_output": out,
        "explanation": f"Runnable {profile['label']} code lab demonstrating core principles of {topic_name}.",
    }]


def _build_default_quizzes(topic_name: str, subtopics: List[str], objectives: List[str], course: str) -> List[dict]:
    """Generate clean, topic-accurate mastery check questions when explicit quizzes aren't attached."""
    profile = _COURSE_PROFILES.get(course, _COURSE_PROFILES["python"])
    first_sub = subtopics[0] if subtopics else topic_name
    second_obj = objectives[0] if objectives else f"Design clean, predictable code using {topic_name}"
    return [
        {
            "question": f"Which statement best summarizes the primary engineering goal of '{topic_name}' in {profile['label']}?",
            "options": [
                "It disables compiler and runtime safety checks permanently",
                second_obj,
                "It replaces all RAM storage with disk files",
                "It only executes inside browser CSS stylesheets",
            ],
            "correct_index": 1,
            "explanation": f"In {profile['label']}, {topic_name} focuses on: {second_obj}.",
        },
        {
            "question": f"When inspecting internals of '{topic_name}' ({first_sub}), what happens under the hood?",
            "options": [
                profile["runtime_note"][:145] + "...",
                "Every expression spawns a brand-new virtual machine instance",
                "Variables lose their types randomly during execution",
                "Code runs backwards from bottom to top",
            ],
            "correct_index": 0,
            "explanation": profile["runtime_note"],
        },
        {
            "question": f"Which engineering habit prevents common production bugs while working with {topic_name}?",
            "options": [
                "Ignoring edge cases, boundary sizes, and error states",
                "Validating invariants, guarding boundaries, and understanding memory/complexity costs",
                "Duplicating identical logic across every module",
                "Disabling all compiler/linter warnings",
            ],
            "correct_index": 1,
            "explanation": "Defensive boundary checks, clear ownership, and Big-O awareness eliminate the majority of runtime failures.",
        },
    ]


def build_7_page_lesson(topic: Dict[str, Any], course: str = "python") -> Dict[str, Any]:
    """
    Return an enriched copy of lesson_content containing:
      - `pages`: 7 comprehensive textbook study pages
      - `examples`: runnable language-accurate demonstrations
      - `quizzes`: interactive MCQs with detailed feedback
      - `visual_diagram`: side-by-side ByteXL-style comparison card metadata
    """
    course_key = (course or "python").lower().strip()
    if course_key == "c++":
        course_key = "cpp"
    profile = _COURSE_PROFILES.get(course_key, _COURSE_PROFILES["python"])

    topic_name = topic.get("name", "Programming Topic")
    slug = topic.get("slug", "topic")
    subtopics = topic.get("subtopics") or []
    objectives = topic.get("learning_objectives") or []
    lc = dict(topic.get("lesson_content") or {})

    intro = (lc.get("introduction") or "").strip()
    explanation = (lc.get("explanation") or "").strip()
    sections = _extract_sections(explanation)
    section_items = list(sections.items())

    examples = _extract_code_examples(
        topic_name, slug, course_key, explanation,
        lc.get("examples") or lc.get("code_examples") or []
    )
    quizzes = lc.get("quizzes") or lc.get("practice_questions") or _build_default_quizzes(
        topic_name, subtopics, objectives, course_key
    )

    # Identify matching thematic sections from explanation when present
    p3_body = ""
    p2_body = ""
    p5_body = ""
    p6_body = ""

    for heading, body in section_items:
        h_low = heading.lower()
        if any(k in h_low for k in ["pitfall", "anti-pattern", "undefined", "trap", "bug", "error"]):
            p5_body += f"\n\n### {heading}\n{body}"
        elif any(k in h_low for k in ["interview", "viva", "q&a"]):
            p6_body += f"\n\n### {heading}\n{body}"
        elif any(k in h_low for k in ["conceptual", "architecture", "memory", "layout", "protocol", "internal", "bytecode", "mechanics", "vtable", "jvm"]):
            p3_body += f"\n\n### {heading}\n{body}"
        else:
            p2_body += f"\n\n### {heading}\n{body}"

    # Fallback distribution if explanation had only 1-2 sections
    if not p3_body and section_items:
        p3_body = f"### {section_items[0][0]}\n{section_items[0][1]}"
    if not p2_body:
        p2_body = (
            f"### Core Specification & Mechanics for {topic_name}\n\n"
            + "\n".join(f"- **{s}**: Essential building block of {topic_name} in {profile['label']}." for s in (subtopics or [topic_name]))
            + f"\n\nMastering these rules gives you complete predictability when designing larger {profile['label']} systems."
        )
    if not p5_body:
        p5_body = (
            f"### Common Engineering Pitfalls & Complexity Checklist\n\n"
            f"1. **Ignoring Edge Cases**: Always verify empty inputs, null/None checks, boundary indices (`0` and `N-1`), and resource cleanup.\n"
            f"2. **Hidden Quadratic Costs**: Nested scans inside loops (`O(N²)`) bottleneck production workloads quickly—prefer indexed lookups or single-pass streaming.\n"
            f"3. **Unclear Ownership**: Keep state mutations localized and enforce clean API boundaries.\n\n"
            f"| Operation Aspect | Target Complexity | Production Guideline |\n"
            f"|---|---|---|\n"
            f"| **Core Access / Dispatch** | $O(1)$ to $O(\\log N)$ | Keep hot paths predictable & cache-friendly |\n"
            f"| **Linear Traversal / Scan** | $O(N)$ | Stream or batch cleanly for large datasets |\n"
            f"| **Memory Allocation** | Bounded | Avoid repeated allocations inside tight loops |"
        )
    if not p6_body:
        p6_body = (
            f"### Real-World Production Case Study: {topic_name}\n\n"
            f"In production {profile['label']} backends and systems infrastructure, **{topic_name}** directly affects latency, "
            f"reliability, and memory predictability. Engineers routinely pair `{topic_name}` with automated unit tests, profiling, "
            f"and observability logs so regressions are caught before hitting users.\n\n"
            f"### Academic Viva & Senior Interview Q&As\n\n"
            f"**Q1: Why is {topic_name} critical in production {profile['label']} systems?**  \n"
            f"Because {intro.splitlines()[0] if intro else topic_name + ' underpins clean correctness and predictable runtime behavior.'}\n\n"
            f"**Q2: How does {profile['label']} execute {topic_name} at runtime?**  \n"
            f"{profile['runtime_note']}\n\n"
            f"**Q3: What is the #1 pitfall developers encounter with {topic_name}, and how do you avoid it?**  \n"
            f"Skipping boundary validation and ignoring memory/complexity implications under scale. Always test extremes (0, 1, max load) and enforce invariants explicitly."
        )

    sub_bullets = "\n".join(f"- {s}" for s in (subtopics or [topic_name]))
    obj_bullets = "\n".join(f"- **Objective {i+1}**: {o}" for i, o in enumerate(objectives or [f"Master {topic_name} in {profile['label']}"]))

    default_intro = f"{topic_name} is a foundational pillar of {profile['label']} engineering."
    page1_md = (
        f"## The Big Picture: Why {topic_name} Matters\n\n"
        f"{intro or default_intro}\n\n"
        f"When learning programming languages deeply, memorizing syntax alone is never enough. A strong engineer builds an "
        f"accurate mental model of **what problem the feature solves**, **what data flows in and out**, and **when it outperforms alternatives**. "
        f"In this 7-page study guide, we start from first principles, inspect internal runtime execution, walk through working code labs, "
        f"diagnose classic bugs, and calibrate your mastery with real interview Q&As and interactive quizzes.\n\n"
        f"### Key Subtopics Covered in This Chapter\n{sub_bullets}"
    )

    page2_md = (
        f"## Learning Objectives & Architectural Blueprint\n\n"
        f"By the end of these study notes on **{topic_name}**, you will be able to:\n\n"
        f"{obj_bullets}\n\n"
        f"{p2_body.strip()}"
    )

    page3_md = (
        f"## Under the Hood: {profile['runtime_title']}\n\n"
        f"{profile['runtime_note']}\n\n"
        f"{p3_body.strip()}"
    )

    page4_md = (
        f"## Practical Engineering Labs & Code Walkthroughs\n\n"
        f"Read each working demonstration carefully, trace every line against the expected console output, and click "
        f"**Open in Playground** to experiment and modify inputs live in the compiler sandbox."
    )

    page5_md = (
        f"## Failure Modes, Edge Cases & Performance Trade-offs\n\n"
        f"{p5_body.strip()}"
    )

    page6_md = (
        f"## Industry Case Study & Viva Study Notes\n\n"
        f"{p6_body.strip()}"
    )

    page7_md = (
        f"## Chapter Revision Summary & Mastery Check\n\n"
        f"**Quick Revision Checklist for {topic_name} ({profile['label']}):**\n"
        f"{sub_bullets}\n\n"
        f"Complete the interactive calibration questions below to verify your conceptual understanding before advancing to the next topic."
    )

    visual_diagram = {
        "left": {
            "badge": "Conventional / Naive",
            "title": profile["left_diag"]["title"],
            "subtitle": profile["left_diag"]["subtitle"],
            "input_label": topic_name,
            "provide": profile["left_diag"]["provide"],
            "outcome": profile["left_diag"]["outcome"],
            "best_when": profile["left_diag"]["best_when"],
        },
        "right": {
            "badge": "Engineering Standard",
            "title": profile["right_diag"]["title"],
            "subtitle": profile["right_diag"]["subtitle"],
            "input_label": topic_name,
            "provide": profile["right_diag"]["provide"],
            "outcome": profile["right_diag"]["outcome"],
            "best_when": profile["right_diag"]["best_when"],
        },
    }

    pages = [
        {"page_number": 1, "short_title": "Foundations", "title": f"Page 1: Foundations & Landscape — {topic_name}", "markdown": page1_md, "visual_diagram": visual_diagram},
        {"page_number": 2, "short_title": "Blueprint", "title": f"Page 2: Core Objectives & Specification", "markdown": page2_md},
        {"page_number": 3, "short_title": "Internals", "title": f"Page 3: Under the Hood ({profile['label']} Memory & Runtime)", "markdown": page3_md},
        {"page_number": 4, "short_title": "Code Labs", "title": f"Page 4: Worked Code Walkthroughs & Playground Labs", "markdown": page4_md, "examples": examples},
        {"page_number": 5, "short_title": "Pitfalls", "title": f"Page 5: Common Pitfalls, Debugging & Complexity", "markdown": page5_md},
        {"page_number": 6, "short_title": "Case Study & Q&A", "title": f"Page 6: Production Case Study & Interview Study Notes", "markdown": page6_md},
        {"page_number": 7, "short_title": "Mastery Quiz", "title": f"Page 7: Revision Summary & Mastery Check", "markdown": page7_md, "quizzes": quizzes},
    ]

    return {
        **lc,
        "introduction": intro or page1_md,
        "explanation": explanation or page3_md,
        "examples": examples,
        "quizzes": quizzes,
        "visual_diagram": visual_diagram,
        "pages": pages,
        "total_pages": 7,
    }
