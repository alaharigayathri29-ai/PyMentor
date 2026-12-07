# -*- coding: utf-8 -*-
"""
Python Curriculum Expansion (7 Additional Topics -> 21 Total Python Topics across 7 Modules)
Provides textbook-grade prose, architecture analysis, runnable code demos, pitfalls,
interview Q&As, and interactive mastery quizzes.
"""

PYTHON_EXTRA_TOPICS_BY_MODULE = {
    1: [
        {
            "slug": "input-output-formatting",
            "name": "Console I/O, f-Strings & Type Conversion",
            "order": 3,
            "difficulty": "beginner",
            "icon": "⌨️",
            "subtopics": [
                "Standard Input/Output Streams (stdin, stdout, stderr)",
                "Formatted String Literals (f-Strings) & Format Specifiers",
                "Safe Type Parsing, Validation & Defensive Input Handling",
                "UTF-8 Encoding, Buffering & High-Throughput I/O (sys.stdin)",
            ],
            "learning_objectives": [
                "Master f-string formatting mini-language for alignment, precision, and currency/metrics display",
                "Distinguish between sys.stdin/sys.stdout streams and buffered input()/print() calls",
                "Safely parse user input strings into int, float, and Decimal without runtime ValueError crashes",
                "Handle UTF-8 multi-byte characters and high-volume competitive programming I/O cleanly",
            ],
            "lesson_content": {
                "introduction": (
                    "Every real-world software system communicates across I/O boundaries—reading user commands, streaming logs, "
                    "parsing configuration, and rendering structured human-readable reports. In Python, `input()` and `print()` "
                    "wrap the operating system's standard streams (`sys.stdin` and `sys.stdout`), converting bytes to UTF-8 Unicode "
                    "strings automatically.\n\n"
                    "Modern Python (3.6–3.12+) introduced **Formatted String Literals (`f-strings`)**, which compile formatting expressions "
                    "directly into bytecode (`FORMAT_VALUE` / `BUILD_STRING`), making them both significantly faster and cleaner than legacy "
                    "`%` formatting or `.format()` calls."
                ),
                "explanation": """### 1. Conceptual Architecture & Standard I/O Streams

#### 1.1 How `input()` and `print()` Talk to the OS
When a Python process starts, the OS assigns three standard file descriptors:
- **FD 0 (`sys.stdin`)**: Standard Input — keyboard or piped stream data.
- **FD 1 (`sys.stdout`)**: Standard Output — line-buffered console output.
- **FD 2 (`sys.stderr`)**: Standard Error — unbuffered diagnostic and error stream.

Calling `input(prompt)` writes `prompt` to `sys.stdout`, flushes the buffer, blocks until a newline (`\\n`) arrives from `sys.stdin`, strips the trailing newline, and returns a **`str` object** (always `str`, never `int`).

#### 1.2 The f-String Formatting Mini-Language
```python
latency_ms = 14.2857
status = "HEALTHY"
print(f"[{status:^10}] Avg Latency: {latency_ms:06.2f} ms | Ratio: {0.875:.1%}")
```
Format specifiers follow `{expression:fill align width .precision type}`:
- `<`, `>`, `^` — Left, right, or center alignment.
- `,` or `_` — Thousands separator (`1_000_000` -> `1,000,000`).
- `.2f` — Fixed-point decimal with 2 digits after decimal.
- `=` debug syntax (Python 3.8+): `f"{latency_ms=}"` prints `latency_ms=14.2857`.

### 2. Polyglot Comparative I/O & Formatting Matrix

| Feature | Python 3.12 | ANSI C | Modern C++20 | Enterprise Java 21 |
|---|---|---|---|---|
| **Standard Input** | `input()` / `sys.stdin.readline()` | `scanf()` / `fgets()` | `std::cin` / `std::getline()` | `Scanner` / `BufferedReader` |
| **Formatted Output** | `f"val={x:.2f}"` | `printf("val=%.2f", x)` | `std::format("val={:.2f}", x)` | `String.format("val=%.2f", x)` |
| **Type Safety** | Runtime checks | Unsafe format specifiers | Compile-time checked (`std::format`) | Runtime `IllegalFormatException` |

### 3. Production Patterns & Defensive Input Parsing
Never assume `int(input())` succeeds on untrusted user input. Wrap parsing in explicit validation helpers or use `sys.stdin.buffer` when processing millions of lines in ETL pipelines.

```python
def parse_positive_int(raw_text: str) -> int:
    cleaned = raw_text.strip()
    if not cleaned.isdigit():
        raise ValueError(f"Expected positive integer, got: {cleaned!r}")
    return int(cleaned)
```

### 4. Common Pitfalls & Anti-Patterns
1. **Using `input()` inside tight loops on 100,000+ lines**: `input()` acquires locks and parses prompts repeatedly; `sys.stdin.read().split()` is up to 10× faster.
2. **Mixing `print()` debug output with stdout pipelines**: Logs should go to `sys.stderr` (`print("err", file=sys.stderr)`) or the `logging` module.
3. **Evaluating user input with `eval()`**: Never pass `input()` into `eval()`—it executes arbitrary malicious code.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: Why does `input()` always return `str` even when the user enters `42`?**  
Because standard input is a byte stream decoded as text; the interpreter cannot guess whether `"007"` should be an ID string or integer `7`. Explicit conversion (`int()`, `float()`, `Decimal()`) prevents silent data corruption.

**Q2: Why are f-strings faster than `str.format()`?**  
f-strings are parsed at compile time into bytecode operations (`FORMAT_VALUE`), avoiding dictionary lookups and function-call parsing overhead at runtime.
""",
                "examples": [
                    {
                        "title": "Production Metrics Dashboard Formatter with f-Strings",
                        "code": """service = "auth-gateway"
requests = 128450
errors = 37
latency = 18.436

error_rate = errors / requests
print(f"Service: {service:<15} | Requests: {requests:,}")
print(f"Latency: {latency:.2f} ms    | Error Rate: {error_rate:.4%}")
print(f"Debug Check -> {requests=}, {errors=}")""",
                        "expected_output": """Service: auth-gateway    | Requests: 128,450
Latency: 18.44 ms    | Error Rate: 0.0288%
Debug Check -> requests=128450, errors=37""",
                        "explanation": "Uses alignment (`<15`), comma grouping (`,`), percentage formatting (`.4%`), and self-documenting `=` expressions."
                    },
                    {
                        "title": "Defensive User Input Conversion Pipeline",
                        "code": """raw_samples = [" 42 ", "-7", "abc", "105"]
valid_scores = []

for item in raw_samples:
    try:
        val = int(item.strip())
        if 0 <= val <= 100:
            valid_scores.append(val)
        else:
            print(f"Skipped out-of-range score: {val}")
    except ValueError:
        print(f"Skipped invalid integer: {item!r}")

print("Clean Scores:", valid_scores)""",
                        "expected_output": """Skipped out-of-range score: -7
Skipped invalid integer: 'abc'
Skipped out-of-range score: 105
Clean Scores: [42]""",
                        "explanation": "Demonstrates stripping whitespace, catching `ValueError`, and enforcing domain bounds before storing parsed input."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What is the data type returned by Python's built-in `input()` function when the user types `2026`?",
                        "options": ["int", "str", "float", "bytes"],
                        "correct_index": 1,
                        "explanation": "`input()` always returns a `str` representing the line read from standard input."
                    },
                    {
                        "question": "What does `f\"{value:,.2f}\"` produce when `value = 12345.678`?",
                        "options": ["12345.68", "12,345.68", "12,345.67", "12345.678"],
                        "correct_index": 1,
                        "explanation": "The comma adds thousands grouping and `.2f` rounds to two decimal places."
                    },
                    {
                        "question": "Which stream should diagnostic error messages be written to in CLI applications?",
                        "options": ["sys.stdin", "sys.stdout", "sys.stderr", "sys.argv"],
                        "correct_index": 2,
                        "explanation": "`sys.stderr` separates diagnostic/error output from normal piped program output on `sys.stdout`."
                    }
                ],
            },
        }
    ],
    2: [
        {
            "slug": "iterators-generators",
            "name": "Iterators, Generators & Lazy Evaluation",
            "order": 6,
            "difficulty": "intermediate",
            "icon": "🌊",
            "subtopics": [
                "The Iteration Protocol: `__iter__()` and `__next__()` Under the Hood",
                "Generator Functions (`yield`) & Suspended Stack Frames",
                "Memory Efficiency: O(1) Streaming vs O(N) List Materialization",
                "Generator Pipelines, `yield from`, and Infinite Data Streams",
            ],
            "learning_objectives": [
                "Implement custom iterable objects conforming to Python's Iterator Protocol",
                "Explain how `yield` suspends and resumes a function's execution frame in memory",
                "Replace gigabyte-sized intermediate lists with O(1) memory generator pipelines",
                "Use `itertools` (`islice`, `chain`, `groupby`) for composable stream processing",
            ],
            "lesson_content": {
                "introduction": (
                    "Processing 50 GB log files or infinite sensor streams in RAM would crash most servers immediately if you "
                    "loaded every line into a `list`. Python solves this elegantly through **Lazy Evaluation**: computing elements "
                    "strictly on demand, one item at a time.\n\n"
                    "At the core of Python's `for` loop lies the **Iterator Protocol** (`__iter__` and `__next__`). Generators "
                    "built with `yield` automate this protocol by compiling a function into a resumable state machine whose stack "
                    "frame pauses between values and consumes only a few hundred bytes of RAM regardless of dataset size."
                ),
                "explanation": """### 1. Conceptual Architecture & Suspended Frames

#### 1.1 Iterable vs. Iterator
- **Iterable**: An object implementing `__iter__()` that returns an iterator (e.g., `list`, `str`, `dict`). Can be iterated multiple times.
- **Iterator**: An object implementing both `__iter__()` (returning `self`) and `__next__()` (returning the next element or raising `StopIteration`). Exhausted after one pass!

#### 1.2 How `yield` Suspends a `PyFrameObject`
Unlike normal functions whose stack frame is destroyed on `return`, calling a generator function creates a `PyGenObject` wrapping a heap-allocated `PyFrameObject`. Each `next(gen)` resumes bytecode execution at `f_lasti` (the last instruction offset) until the next `yield`, saving all local variables intact!

### 2. Memory Footprint Comparison
| Strategy for 10,000,000 Integers | Peak Memory Usage | Startup Latency | Re-iterable? |
|---|---|---|---|
| `nums = [x*x for x in range(10**7)]` | **~400 MB RAM** | High (must compute all) | Yes |
| `nums = (x*x for x in range(10**7))` | **~200 Bytes** | $O(1)$ Instant | No (single pass) |

### 3. Building Composable Data Engineering Pipelines
Generators shine when chained together like UNIX pipes:
```python
def read_lines(logs):
    for line in logs:
        yield line.strip()

def filter_errors(lines):
    for line in lines:
        if "ERROR" in line:
            yield line
```
Nothing executes until the final consumer pulls an item via `for err in filter_errors(read_lines(raw_logs)):`.

### 4. Common Pitfalls & Anti-Patterns
1. **Re-using an exhausted generator**: Calling `len(list(gen))` consumes the generator; a second loop over `gen` yields 0 items!
2. **Returning a list instead of yielding in streaming ETL**: Causes Out-Of-Memory (`MemoryError`) kills in Docker containers.
3. **Forgetting `StopIteration` handling**: Manually calling `next(it)` without a default `next(it, None)` raises `StopIteration` at exhaustion.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: What is the difference between `return` and `yield` in a Python function?**  
`return` terminates the function permanently and destroys its stack frame; `yield` pauses execution, emits a value to the caller, and preserves the frame state on the heap until the next `next()` call.

**Q2: How does `yield from` improve nested generators?**  
`yield from subgen` delegates iteration and exceptions directly to `subgen` without writing an explicit inner `for` loop, making recursive tree traversals clean and fast.
""",
                "examples": [
                    {
                        "title": "O(1) Memory Fibonacci Stream Generator",
                        "code": """def fibonacci_stream(limit):
    a, b = 0, 1
    count = 0
    while count < limit:
        yield a
        a, b = b, a + b
        count += 1

stream = fibonacci_stream(8)
print("Generator object created instantly:", type(stream).__name__)
print("First 8 values:", list(stream))
print("After exhaustion:", list(stream))""",
                        "expected_output": """Generator object created instantly: generator
First 8 values: [0, 1, 1, 2, 3, 5, 8, 13]
After exhaustion: []""",
                        "explanation": "Each value is generated lazily on demand. Once exhausted, subsequent iteration produces an empty sequence."
                    },
                    {
                        "title": "Lazy Streaming Pipeline for Server Log Analysis",
                        "code": """logs = [
    "INFO User login id=42",
    "ERROR Database timeout ms=5100",
    "WARN Disk usage 82%",
    "ERROR Payment gateway 503",
]

error_lines = (line for line in logs if line.startswith("ERROR"))
codes = (line.split()[-1] for line in error_lines)

for code in codes:
    print("Alert Triggered ->", code)""",
                        "expected_output": """Alert Triggered -> ms=5100
Alert Triggered -> 503""",
                        "explanation": "Chains two generator expressions so only matching error lines are tokenized, consuming constant memory."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What exception does an iterator raise when there are no more elements left to yield?",
                        "options": ["IndexError", "StopIteration", "EndOfStreamError", "GeneratorExit"],
                        "correct_index": 1,
                        "explanation": "Python's iterator protocol uses `StopIteration` to signal a `for` loop to terminate cleanly."
                    },
                    {
                        "question": "Approximately how much memory does `(x for x in range(1_000_000))` allocate upon creation?",
                        "options": ["~8 MB", "~80 MB", "~200 bytes (O(1))", "~4 GB"],
                        "correct_index": 2,
                        "explanation": "Generator expressions store only the current state and code pointer, giving O(1) memory overhead."
                    },
                    {
                        "question": "What happens if you iterate over the same generator object a second time after finishing it once?",
                        "options": ["It restarts from the beginning", "It raises RuntimeError", "It yields zero items", "It doubles the previous output"],
                        "correct_index": 2,
                        "explanation": "Iterators and generators are stateful single-pass objects; once exhausted, they immediately stop."
                    }
                ],
            },
        }
    ],
    4: [
        {
            "slug": "decorators-hof",
            "name": "Higher-Order Functions & Production Decorators",
            "order": 12,
            "difficulty": "intermediate",
            "icon": "🎀",
            "subtopics": [
                "Functions as First-Class Objects & Higher-Order Composition",
                "Lambda Expressions, `map()`, `filter()` & `sorted(key=...)`",
                "Decorator Mechanics (`@decorator` Syntactic Sugar)",
                "Parameterized Decorators & `@functools.wraps` Metadata Preservation",
            ],
            "learning_objectives": [
                "Design reusable Higher-Order Functions that accept and return callable objects",
                "Write clean `lambda` key functions for multi-field sorting and event callbacks",
                "Build production-grade decorators for timing, caching, retries, and RBAC auth checks",
                "Always preserve `__name__` and `__doc__` with `@functools.wraps`",
            ],
            "lesson_content": {
                "introduction": (
                    "In Python, functions are first-class objects—they live on the heap just like integers or dictionaries, meaning "
                    "they can be passed as arguments, stored in dispatch tables, and returned from factory functions.\n\n"
                    "**Decorators** leverage closures and first-class functions to wrap existing behavior without touching the core "
                    "business logic. Web frameworks like FastAPI (`@app.get`), Flask, and pytest (`@pytest.fixture`) rely heavily "
                    "on decorators for routing, authentication, logging, and dependency injection."
                ),
                "explanation": """### 1. Decorator Architecture Under the Hood

#### 1.1 What `@my_decorator` Actually Compiles To
Writing:
```python
@log_execution
def process_payment(amount):
    return amount * 1.02
```
is 100% equivalent to:
```python
def process_payment(amount):
    return amount * 1.02
process_payment = log_execution(process_payment)
```
The outer decorator accepts `func`, defines a nested `wrapper(*args, **kwargs)` closure, and returns `wrapper`.

#### 1.2 Why `@functools.wraps(func)` is Mandatory
Without `@functools.wraps(func)`, `process_payment.__name__` silently turns into `"wrapper"`, breaking Sphinx docs, FastAPI OpenAPI route generation, and stack trace debugging! `@functools.wraps` copies `__name__`, `__doc__`, `__annotations__`, and `__wrapped__` onto `wrapper`.

### 2. Polyglot Comparison: Cross-Cutting Concerns
| Language | Mechanism | Runtime Cost | Primary Use Case |
|---|---|---|---|
| **Python** | `@decorator` closures | Thin wrapper call | Routing, Auth, Caching (`@lru_cache`), Retries |
| **Java** | `@Annotation` + Dynamic Proxy / Spring AOP | Reflection / Bytecode Proxy | `@Transactional`, `@GetMapping`, Security |
| **C++** | Higher-order Templates / CRTP | Zero-cost compile-time | Policy-based design, compile-time wrappers |

### 3. Parameterized Decorators (3-Level Nesting)
To accept configuration like `@retry(max_attempts=3)`, add one outer factory layer:
1. `retry(max_attempts=3)` receives config and returns `decorator`.
2. `decorator(func)` receives the target function and returns `wrapper`.
3. `wrapper(*args, **kwargs)` executes at call time with retry logic.

### 4. Common Pitfalls & Anti-Patterns
1. **Forgetting `return func(*args, **kwargs)` inside `wrapper`**: Causes the decorated function to silently return `None`.
2. **Executing `func()` during decoration time instead of inside `wrapper()`**: Runs the target function when the module imports instead of when called.
3. **Omitting `*args, **kwargs`**: Restricts the decorator to zero-argument functions only.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: When does a decorator function execute in Python?**  
The decorator itself runs once at **function definition / module import time**. Its returned `wrapper` executes every time the decorated function is actually invoked.

**Q2: How do stacked decorators execute?**  
If `@A` is placed above `@B` on `def f()`, `@B` wraps `f` first (`B(f)`), then `@A` wraps the result (`A(B(f))`). At call time, `A`'s pre-logic runs first, then `B`'s, then `f`.
""",
                "examples": [
                    {
                        "title": "Production Latency Timer Decorator with @functools.wraps",
                        "code": """import functools
import time

def measure_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"[METRIC] {func.__name__} executed in {elapsed_ms:.3f} ms")
        return result
    return wrapper

@measure_time
def sum_squares(n):
    \"\"\"Compute sum of squares up to n.\"\"\"
    return sum(i * i for i in range(n))

ans = sum_squares(10000)
print("Result:", ans, "| Metadata kept:", sum_squares.__name__)""",
                        "expected_output": """[METRIC] sum_squares executed in 0.850 ms
Result: 333283335000 | Metadata kept: sum_squares""",
                        "explanation": "`@functools.wraps(func)` preserves `sum_squares.__name__` while wrapping execution with timing telemetry."
                    },
                    {
                        "title": "Multi-Field Sorting Using Higher-Order Key Lambdas",
                        "code": """students = [
    {"name": "Asha", "score": 92, "time": 45},
    {"name": "Bala", "score": 92, "time": 30},
    {"name": "Chitra", "score": 88, "time": 25},
]

ranked = sorted(students, key=lambda s: (-s["score"], s["time"]))
for rank, st in enumerate(ranked, 1):
    print(f"#{rank}: {st['name']} (Score={st['score']}, Time={st['time']}m)")""",
                        "expected_output": """#1: Bala (Score=92, Time=30m)
#2: Asha (Score=92, Time=45m)
#3: Chitra (Score=88, Time=25m)""",
                        "explanation": "Tuple keys inside `sorted(key=...)` break ties cleanly: highest score first (`-s['score']`), then fastest completion time."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why should you always apply `@functools.wraps(func)` inside a custom decorator?",
                        "options": [
                            "To make the decorator run asynchronously",
                            "To preserve the original function's `__name__`, `__doc__`, and metadata",
                            "To bypass Python's recursion limit",
                            "To convert arguments into JSON automatically"
                        ],
                        "correct_index": 1,
                        "explanation": "Without `@functools.wraps`, the decorated function reports `wrapper` as its `__name__` and loses its docstring."
                    },
                    {
                        "question": "How many nested function levels are needed to write a decorator that accepts parameters like `@retry(times=3)`?",
                        "options": ["1 level", "2 levels", "3 levels", "4 levels"],
                        "correct_index": 2,
                        "explanation": "Level 1 takes parameters (`times`), Level 2 takes the target function (`func`), and Level 3 is the call-time `wrapper(*args, **kwargs)`."
                    },
                    {
                        "question": "If `@auth` is stacked above `@cache` on `def fetch()`, which wrapper executes FIRST when `fetch()` is called?",
                        "options": ["@cache", "@auth", "fetch body", "Both run in parallel"],
                        "correct_index": 1,
                        "explanation": "`@auth` wraps `@cache(fetch)`, so calling `fetch()` enters the outer `@auth` wrapper before `@cache`."
                    }
                ],
            },
        },
        {
            "slug": "recursion-dp",
            "name": "Recursion, Call Stack & Memoization",
            "order": 13,
            "difficulty": "intermediate",
            "icon": "🔁",
            "subtopics": [
                "Anatomy of Recursive Calls: Base Case vs Recursive Step",
                "Visualizing Call Stack Frames & Stack Overflow (`RecursionError`)",
                "Exponential Overlapping Subproblems & Dynamic Programming Memoization",
                "Using `@functools.lru_cache` & Iterative Conversion Strategies",
            ],
            "learning_objectives": [
                "Decompose tree, graph, and divide-and-conquer problems into clean base and recursive cases",
                "Trace stack depth and understand Python's default recursion limit (1000 frames)",
                "Eliminate O(2^N) redundant computations using dictionaries or `@functools.lru_cache`",
                "Know when to convert deep recursion into explicit stack-based iteration",
            ],
            "lesson_content": {
                "introduction": (
                    "**Recursion** occurs when a function solves a problem by reducing it into smaller self-similar subproblems "
                    "and calling itself. Trees, AST compilers, JSON parsers, filesystem crawlers, and divide-and-conquer algorithms "
                    "(MergeSort, QuickSort) are naturally recursive.\n\n"
                    "However, naive recursion can explode into $O(2^N)$ redundant calls or overflow the call stack. Combining recursion "
                    "with **Memoization** (`@functools.lru_cache`) turns exponential algorithms into blazing-fast $O(N)$ dynamic programming."
                ),
                "explanation": """### 1. Call Stack Mechanics & Complexity

#### 1.1 Stack Frame Allocation Per Call
Every recursive call pushes a fresh `PyFrameObject` (~300–500 bytes) onto the Python call stack. Unlike Scheme or some C++ compilers (`-O2`), **CPython does NOT perform Tail-Call Optimization (TCO)** because keeping full stack frames makes tracebacks accurate for debugging.

By default, `sys.getrecursionlimit()` is **1000** frames; exceeding it raises `RecursionError: maximum recursion depth exceeded`.

#### 1.2 Naive Recursion vs Memoized Recursion (Fibonacci)
| Approach | `fib(40)` Operations | Time Complexity | Space Complexity |
|---|---|---|---|
| Naive Recursive `fib(n-1)+fib(n-2)` | ~331,160,281 calls | $O(2^N)$ | $O(N)$ call stack |
| Memoized `@lru_cache` | **41 calls** | $O(N)$ | $O(N)$ cache + stack |
| Iterative Bottom-Up Loop | **40 iterations** | $O(N)$ | **$O(1)$ constant!** |

### 2. Polyglot Recursion & Stack Limits
- **C / C++**: Stack size is fixed by the OS (typically 1 MB to 8 MB); deep recursion causes immediate hardware `SIGSEGV` stack overflow crashes without a friendly exception.
- **Python**: Enforces a software guard (`RecursionError`) before crashing the C stack.

### 3. Production Tree & JSON Traversal Pattern
Always guard against cyclic structures (`visited` set) and excessive depth when traversing untrusted JSON or directory trees.

### 4. Common Pitfalls & Anti-Patterns
1. **Missing or unreachable Base Case**: Leads directly to `RecursionError`.
2. **Mutable default memo dictionary**: `def solve(n, memo={}):` leaks cached entries across independent calls if keys collide or state mutates.
3. **Recursing over linear lists of length 50,000**: Use a `while` loop or explicit `collections.deque` stack instead.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: Why doesn't Python implement Tail-Call Optimization?**  
Guido van Rossum intentionally omitted TCO because discarding intermediate stack frames destroys stack trace visibility during production crashes and encourages iterative generators instead.

**Q2: When should you convert recursion to an explicit stack?**  
Whenever input depth can exceed ~500–1000 levels (such as deep graphs, unaligned linked lists, or arbitrary user-uploaded XML/JSON trees).
""",
                "examples": [
                    {
                        "title": "Exponential vs Memoized Recursion Speedup",
                        "code": """from functools import lru_cache

@lru_cache(maxsize=None)
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    return climb_stairs(n - 1) + climb_stairs(n - 2)

print("Ways for 10 steps:", climb_stairs(10))
print("Ways for 35 steps:", climb_stairs(35))
print("Cache stats:", climb_stairs.cache_info())""",
                        "expected_output": """Ways for 10 steps: 89
Ways for 35 steps: 14930352
Cache stats: CacheInfo(hits=33, misses=35, maxsize=None, currsize=35)""",
                        "explanation": "`@lru_cache` caches previously computed subproblems so `climb_stairs(35)` takes 35 unique computations instead of ~29 million."
                    },
                    {
                        "title": "Recursive Nested Directory / Tree Sum",
                        "code": """file_tree = {
    "name": "root",
    "size": 0,
    "children": [
        {"name": "main.py", "size": 120, "children": []},
        {"name": "utils", "size": 0, "children": [
            {"name": "db.py", "size": 340, "children": []},
            {"name": "auth.py", "size": 240, "children": []},
        ]},
    ],
}

def total_bytes(node):
    return node["size"] + sum(total_bytes(c) for c in node["children"])

print("Total project size (bytes):", total_bytes(file_tree))""",
                        "expected_output": """Total project size (bytes): 700""",
                        "explanation": "Divide-and-conquer recursion aggregates leaf sizes upward cleanly across arbitrary nesting levels."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens if a recursive function lacks a reachable base case in Python?",
                        "options": ["Memory leak without error", "RecursionError is raised", "System reboots", "Returns None"],
                        "correct_index": 1,
                        "explanation": "Python tracks stack depth and raises `RecursionError` once the recursion limit (default 1000) is exceeded."
                    },
                    {
                        "question": "What does `@functools.lru_cache` reduce naive recursive Fibonacci time complexity from and to?",
                        "options": ["O(N²) to O(N log N)", "O(2^N) to O(N)", "O(N) to O(1)", "O(N!) to O(N²)"],
                        "correct_index": 1,
                        "explanation": "Memoizing overlapping subproblems ensures each `fib(k)` is computed at most once, reducing exponential $O(2^N)$ to linear $O(N)$."
                    },
                    {
                        "question": "Does CPython optimize tail-recursive functions into loops automatically?",
                        "options": ["Yes, always", "Only with -O flag", "No, Python preserves stack frames for tracebacks", "Only for integers"],
                        "correct_index": 2,
                        "explanation": "CPython deliberately avoids Tail-Call Optimization so error tracebacks retain exact line-by-line call history."
                    }
                ],
            },
        }
    ],
    5: [
        {
            "slug": "encapsulation-polymorphism",
            "name": "Properties, Abstract Classes & Polymorphism",
            "order": 15,
            "difficulty": "intermediate",
            "icon": "🎭",
            "subtopics": [
                "Encapsulation & Name Mangling (`_protected`, `__private`)",
                "Descriptors & `@property` Validation Without Breaking Callers",
                "Duck Typing vs Structural Protocols (`typing.Protocol`)",
                "Abstract Base Classes (`abc.ABC` & `@abstractmethod`)",
            ],
            "learning_objectives": [
                "Protect class invariants using `@property` getters and setters",
                "Understand how Python's name mangling (`__attr`) works under the hood",
                "Enforce polymorphic contracts using `abc.ABC` and `typing.Protocol`",
                "Design decoupled service plugins that follow the Open/Closed Principle",
            ],
            "lesson_content": {
                "introduction": (
                    "Large software teams succeed by hiding fragile internal state behind clean, stable interfaces. Unlike Java or C++, "
                    "which enforce strict compile-time `private` and `protected` keywords, Python embraces **\"We are all consenting adults\"** "
                    "while giving engineers powerful runtime descriptors (`@property`) and explicit interface contracts (`abc.ABC`, `Protocol`).\n\n"
                    "**Polymorphism** lets unified business logic operate interchangeably across different concrete implementations—"
                    "whether storing data to PostgreSQL, Redis, or an in-memory test mock—without `if/elif` type branching."
                ),
                "explanation": """### 1. Encapsulation & `@property` Descriptor Protocol

#### 1.1 Attribute Conventions vs Name Mangling
- `self.name`: Public API attribute.
- `self._cache`: Single underscore — cultural signal that this attribute is internal/protected.
- `self.__secret`: Double underscore — triggers **name mangling** at compile time to `_ClassName__secret` to avoid accidental subclass collisions.

#### 1.2 Computed & Validated Attributes with `@property`
In Java, refactoring a public field `user.age` into a validated getter requires breaking every caller (`user.getAge()`). In Python, you start with public attributes and upgrade them seamlessly to `@property` later—callers still write `account.balance = 500`, and Python automatically invokes your setter validator!

### 2. Polymorphism: Duck Typing vs ABC vs Protocols
| Style | Check Time | Inheritance Needed? | Ideal For |
|---|---|---|---|
| **Duck Typing** | Runtime | No | Rapid scripting & built-in protocols |
| **`abc.ABC`** | Instantiation time | Yes (explicit subclass) | Plugin frameworks & shared base logic |
| **`typing.Protocol`** | Static (`mypy`/IDE) | No (structural typing) | Clean microservices & decoupled interfaces |

### 3. Production Design Example: Payment Processor Contract
Using `ABC` guarantees nobody can instantiate a broken subclass without implementing `.charge()`.

### 4. Common Pitfalls & Anti-Patterns
1. **Writing trivial `get_x()` / `set_x()` boilerplate everywhere like Java**: Use plain attributes until validation is actually needed, then switch to `@property`.
2. **Accessing `self.x` inside `@x.setter`**: Causes infinite recursion (`RecursionError`)! Store the backing value in `self._x`.
3. **Using `isinstance(obj, ConcreteClass)` everywhere**: Defeats polymorphism; check abstract interfaces or rely on duck typing.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: Does `__private` make an attribute truly inaccessible in Python?**  
No. Python mangles `obj.__balance` to `obj._BankAccount__balance` to prevent accidental inheritance overrides, not to provide cryptographic security.

**Q2: What happens if a subclass forgets to implement an `@abstractmethod`?**  
Python raises `TypeError: Can't instantiate abstract class ... without an implementation for abstract method ...` when you try to instantiate it.
""",
                "examples": [
                    {
                        "title": "Validated Bank Account with @property Setter",
                        "code": """class Wallet:
    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner
        self.balance = balance  # routes through @balance.setter!

    @property
    def balance(self) -> float:
        return self._balance

    @balance.setter
    def balance(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("Wallet balance cannot be negative!")
        self._balance = round(amount, 2)

w = Wallet("Gayatri", 150.556)
print(f"{w.owner}'s Balance: ${w.balance}")
try:
    w.balance = -20
except ValueError as err:
    print("Blocked invalid state:", err)""",
                        "expected_output": """Gayatri's Balance: $150.56
Blocked invalid state: Wallet balance cannot be negative!""",
                        "explanation": "Calling `self.balance = balance` inside `__init__` enforces validation from object creation onward."
                    },
                    {
                        "title": "Polymorphic Notification Engine via abc.ABC",
                        "code": """from abc import ABC, abstractmethod

class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        pass

class EmailNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"[EMAIL] Dispatched: {message}"

class SlackNotifier(Notifier):
    def send(self, message: str) -> str:
        return f"[SLACK] Posted: {message}"

channels = [EmailNotifier(), SlackNotifier()]
for ch in channels:
    print(ch.send("Deploy succeeded!"))""",
                        "expected_output": """[EMAIL] Dispatched: Deploy succeeded!
[SLACK] Posted: Deploy succeeded!""",
                        "explanation": "The notification loop calls `ch.send()` uniformly without caring about transport implementations."
                    }
                ],
                "quizzes": [
                    {
                        "question": "If a class `Account` defines `self.__pin = 1234`, what attribute name does Python internally store?",
                        "options": ["self.pin", "self.__pin", "self._Account__pin", "self._pin"],
                        "correct_index": 2,
                        "explanation": "Double-leading underscores trigger name mangling into `_ClassName__attr`."
                    },
                    {
                        "question": "What error occurs if a `@property` setter writes `self.age = val` instead of `self._age = val`?",
                        "options": ["SyntaxError", "AttributeError", "RecursionError", "TypeError"],
                        "correct_index": 2,
                        "explanation": "Assigning to `self.age` inside the `age` setter calls the setter again infinitely until `RecursionError`."
                    },
                    {
                        "question": "Which Python module provides `@abstractmethod` to enforce interface contracts?",
                        "options": ["functools", "abc", "typing", "collections"],
                        "correct_index": 1,
                        "explanation": "The `abc` (Abstract Base Classes) module defines `ABC` and `@abstractmethod`."
                    }
                ],
            },
        },
        {
            "slug": "dataclasses-design",
            "name": "Dataclasses, __slots__ & SOLID Patterns",
            "order": 16,
            "difficulty": "advanced",
            "icon": "🏛️",
            "subtopics": [
                "Eliminating Boilerplate with `@dataclass` (Python 3.7+)",
                "Immutability (`frozen=True`) & Safe `field(default_factory=list)`",
                "Memory Compression with `__slots__` (Eliminating Per-Instance `__dict__`)",
                "Composition over Inheritance & SOLID Architecture in Python",
            ],
            "learning_objectives": [
                "Use `@dataclass` to auto-generate `__init__`, `__repr__`, and `__eq__` cleanly",
                "Create hashable immutable value objects using `@dataclass(frozen=True)`",
                "Cut RAM usage by up to 50–65% on millions of objects using `slots=True` / `__slots__`",
                "Apply Dependency Inversion & Composition over deep inheritance hierarchies",
            ],
            "lesson_content": {
                "introduction": (
                    "Standard Python classes store instance attributes inside a dynamic heap dictionary (`__dict__`). While flexible, "
                    "each empty `dict` consumes ~100–240 bytes of RAM and requires writing repetitive `__init__`, `__repr__`, and `__eq__` "
                    "boilerplate for data-centric domain models.\n\n"
                    "Modern Python solves both ergonomics and memory efficiency with **`@dataclass(slots=True, frozen=True)`**—giving "
                    "developers clean type-annotated records comparable to Java 21 `record`s or C++ structs while cutting memory overhead drastically."
                ),
                "explanation": """### 1. Memory Layout: `__dict__` vs `__slots__`

#### 1.1 Standard Class Memory Overhead
By default, every instance allocates its own `__dict__` hash table so new attributes can be attached dynamically at runtime. For 1,000,000 telemetry records, allocating 1,000,000 dictionaries wastes hundreds of megabytes and adds GC pressure.

#### 1.2 `__slots__` Fixed Descriptor Array
Declaring `__slots__ = ("x", "y")` or `@dataclass(slots=True)` removes the per-instance `__dict__`, storing field pointers directly in a compact fixed array inside the `PyObject` struct!
- **Memory savings**: Typically **40%–65% less RAM**.
- **Lookup speed**: ~15–20% faster attribute access.

### 2. Polyglot Data Record Comparison
| Language | Feature | Immutability | Memory Model |
|---|---|---|---|
| **Python 3.10+** | `@dataclass(frozen=True, slots=True)` | Optional (`frozen=True`) | Compact C slot pointers |
| **Java 21** | `public record Point(int x, int y)` | Always immutable | Fixed JVM object header + fields |
| **Modern C++** | `struct Point { int x; int y; };` | `const` optional | Zero header overhead, inline contiguous |

### 3. Safe Defaults with `field(default_factory=...)`
Never assign `tags: list = []` directly in a `@dataclass`—Python raises `ValueError: mutable default <class 'list'> for field tags is not allowed: use default_factory` to protect you from shared mutable state bugs! Always write:
```python
tags: list[str] = field(default_factory=list)
```

### 4. Common Pitfalls & Anti-Patterns
1. **Using `frozen=True` while expecting to mutate nested lists**: Freezing prevents rebinding fields (`obj.tags = []`), though nested mutable objects inside remain mutable unless converted to `tuple`.
2. **Over-using deep 5-level inheritance instead of Composition**: Prefer composing small single-responsibility components (`Order` *has a* `PricingPolicy`).

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: Why does `@dataclass` reject `items: list = []`?**  
Because a single list instance would be shared across every created object; `field(default_factory=list)` guarantees each instance receives a fresh independent list.

**Q2: What trade-off comes with `__slots__`?**  
You save massive memory and gain faster attribute lookup, at the cost of no longer being able to attach arbitrary undeclared attributes to instances at runtime.
""",
                "examples": [
                    {
                        "title": "Immutable Thread-Safe Order Record with @dataclass",
                        "code": """from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class StudentRecord:
    student_id: str
    course: str
    scores: tuple[int, ...] = ()

    @property
    def average(self) -> float:
        return round(sum(self.scores) / len(self.scores), 1) if self.scores else 0.0

rec = StudentRecord("STU-001", "Python Systems", (88, 94, 91))
print(rec)
print("Average Score:", rec.average)""",
                        "expected_output": """StudentRecord(student_id='STU-001', course='Python Systems', scores=(88, 94, 91))
Average Score: 91.0""",
                        "explanation": "`frozen=True` makes the record hashable and immutable while `slots=True` eliminates per-instance `__dict__` overhead."
                    },
                    {
                        "title": "Composition Over Inheritance (Dependency Injection)",
                        "code": """from dataclasses import dataclass, field

@dataclass
class Cart:
    items: list[float] = field(default_factory=list)

    def add_item(self, price: float) -> None:
        self.items.append(price)

    def total_with_strategy(self, discount_fn) -> float:
        return round(discount_fn(sum(self.items)), 2)

cart = Cart()
cart.add_item(100.0)
cart.add_item(50.0)
print("Standard:", cart.total_with_strategy(lambda t: t))
print("20% Off :", cart.total_with_strategy(lambda t: t * 0.80))""",
                        "expected_output": """Standard: 150.0
20% Off : 120.0""",
                        "explanation": "Injecting pricing behavior via composition keeps `Cart` clean and extensible without subclass explosion."
                    }
                ],
                "quizzes": [
                    {
                        "question": "How do you safely define an empty list default field inside a Python `@dataclass`?",
                        "options": [
                            "items: list = []",
                            "items: list = field(default_factory=list)",
                            "items: list = None()",
                            "items = list"
                        ],
                        "correct_index": 1,
                        "explanation": "`field(default_factory=list)` calls `list()` freshly for every new instance."
                    },
                    {
                        "question": "What does adding `slots=True` (or `__slots__`) eliminate from each object instance?",
                        "options": ["The class docstring", "The `__init__` method", "The per-instance `__dict__`", "Type hints"],
                        "correct_index": 2,
                        "explanation": "`__slots__` replaces the dynamic per-instance dictionary with compact fixed C slot pointers."
                    },
                    {
                        "question": "Which `@dataclass` parameter makes instances immutable and suitable for use as dictionary keys?",
                        "options": ["locked=True", "const=True", "frozen=True", "static=True"],
                        "correct_index": 2,
                        "explanation": "`@dataclass(frozen=True)` disables attribute reassignment after construction and generates `__hash__`."
                    }
                ],
            },
        }
    ],
    7: [
        {
            "slug": "async-concurrency",
            "name": "Threading, Multiprocessing, GIL & AsyncIO",
            "order": 20,
            "difficulty": "advanced",
            "icon": "⚡",
            "subtopics": [
                "Concurrency vs Parallelism & CPU-Bound vs I/O-Bound Workloads",
                "The CPython Global Interpreter Lock (GIL) Demystified",
                "`threading` & `multiprocessing` (`concurrent.futures` Pools)",
                "`asyncio` Single-Threaded Cooperative Event Loops (`async` / `await`)",
            ],
            "learning_objectives": [
                "Choose accurately between `asyncio`, `threading`, and `multiprocessing` for any workload",
                "Explain why the GIL exists and why `threading` still accelerates I/O-bound tasks",
                "Build non-blocking concurrent pipelines with `asyncio.gather()`",
                "Avoid blocking the event loop with synchronous `time.sleep()` or heavy CPU loops",
            ],
            "lesson_content": {
                "introduction": (
                    "Modern web backends and AI gateways handle thousands of simultaneous network requests—querying databases, "
                    "calling LLM APIs, and reading caches concurrently. Picking the wrong concurrency model in Python can either "
                    "leave your CPUs idle or freeze an entire FastAPI server.\n\n"
                    "Understanding **CPU-bound vs I/O-bound** workloads, CPython's **Global Interpreter Lock (GIL)**, OS processes, "
                    "and **`asyncio` cooperative multitasking** is one of the highest-leverage skills in backend engineering."
                ),
                "explanation": """### 1. Choosing the Right Python Concurrency Model

| Workload Type | Example Tasks | Best Python Tool | Why? |
|---|---|---|---|
| **High-Concurrency Network I/O** | API calls, DB queries, WebSockets | **`asyncio`** (`async`/`await`) | Runs 10,000+ coroutines in 1 thread with KB memory footprint |
| **Blocking Legacy I/O** | Blocking SDKs (`psycopg2`, file trees) | **`ThreadPoolExecutor`** | CPython releases the GIL during OS I/O syscalls |
| **Heavy CPU Compute** | Image encoding, ML math, primes | **`ProcessPoolExecutor`** | Spawns separate OS processes, each with its own GIL & CPU core |

### 2. The Global Interpreter Lock (GIL) Under the Hood
CPython uses **reference counting** (`ob_refcnt`) for memory management. If two threads simultaneously incremented/decremented the same object's `ob_refcnt` without locks, memory corruption or leaks would occur. The GIL is a mutex protecting CPython's internal structures so only one thread executes Python bytecode per process at any instant—**except during blocking I/O or C extensions (NumPy)**, which explicitly release the GIL!

### 3. How `asyncio` Works
An `asyncio` event loop executes coroutines until they hit `await` (e.g., `await asyncio.sleep(1)` or `await httpx.get(...)`). Instead of blocking the CPU thread waiting for packets over the wire, the coroutine yields control back to the event loop, which runs dozens of other ready coroutines!

### 4. Common Pitfalls & Anti-Patterns
1. **Calling synchronous `time.sleep()` or `requests.get()` inside `async def`**: Freezes the entire event loop so zero other users can be served! Use `asyncio.sleep()`, `httpx.AsyncClient`, or `asyncio.to_thread()`.
2. **Forgetting to `await` a coroutine**: Calling `fetch_data()` returns an unexecuted coroutine object and emits `RuntimeWarning: coroutine was never awaited`.

### 5. Senior Engineering Viva Questions (Q&As)
**Q1: If Python has the GIL, why does `threading` speed up web scraping or database calls?**  
Because whenever a thread waits on socket or disk I/O at the OS level, CPython releases the GIL, letting other Python threads run while packets travel across the network.

**Q2: Why does FastAPI run `def` (sync) routes in a threadpool automatically while running `async def` routes directly on the event loop?**  
To keep synchronous blocking libraries (like SQLAlchemy/psycopg2) from freezing the main Uvicorn event loop!
""",
                "examples": [
                    {
                        "title": "Concurrent Async Tasks with asyncio.gather()",
                        "code": """import asyncio

async def fetch_service(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name}: OK ({delay}s)"

async def main():
    results = await asyncio.gather(
        fetch_service("AuthDB", 0.05),
        fetch_service("GeminiAI", 0.08),
        fetch_service("Cache", 0.02),
    )
    for res in results:
        print(res)

asyncio.run(main())""",
                        "expected_output": """AuthDB: OK (0.05s)
GeminiAI: OK (0.08s)
Cache: OK (0.02s)""",
                        "explanation": "All three simulated I/O operations overlap concurrently, completing in ~0.08s total instead of 0.15s."
                    },
                    {
                        "title": "Offloading Blocking CPU/Sync Code with ThreadPoolExecutor",
                        "code": """from concurrent.futures import ThreadPoolExecutor

def check_endpoint(service_id: int) -> str:
    return f"Worker checked service #{service_id}"

with ThreadPoolExecutor(max_workers=3) as pool:
    outputs = list(pool.map(check_endpoint, [101, 102, 103]))

for out in outputs:
    print(out)""",
                        "expected_output": """Worker checked service #101
Worker checked service #102
Worker checked service #103""",
                        "explanation": "`ThreadPoolExecutor` cleanly manages worker threads with automatic shutdown via the `with` context manager."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which Python concurrency tool bypasses the GIL to utilize multiple CPU cores for heavy computation?",
                        "options": ["threading", "asyncio", "multiprocessing / ProcessPoolExecutor", "time.sleep"],
                        "correct_index": 2,
                        "explanation": "`multiprocessing` spawns separate OS processes, each with an independent Python interpreter and GIL."
                    },
                    {
                        "question": "What happens if you call `time.sleep(5)` inside a FastAPI `async def` route handler?",
                        "options": [
                            "Only that request pauses while others run normally",
                            "It blocks the entire event loop for 5 seconds for all concurrent users",
                            "Python converts it to asyncio.sleep automatically",
                            "It raises SyntaxError"
                        ],
                        "correct_index": 1,
                        "explanation": "`time.sleep()` blocks the OS thread running the single-threaded event loop; use `await asyncio.sleep()` instead."
                    },
                    {
                        "question": "Which `asyncio` helper schedules multiple coroutines concurrently and collects all their return values?",
                        "options": ["asyncio.chain()", "asyncio.gather()", "asyncio.join()", "asyncio.pipe()"],
                        "correct_index": 1,
                        "explanation": "`asyncio.gather(*aws)` runs awaitables concurrently and returns results in order."
                    }
                ],
            },
        }
    ],
}
