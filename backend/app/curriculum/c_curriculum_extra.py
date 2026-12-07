# -*- coding: utf-8 -*-
"""
ANSI C Curriculum Expansion (13 Additional Topics -> 21 Total C Topics across 7 Modules)
IDs 1009..1021 preserve existing 1001..1008 without conflict.
"""

C_EXTRA_TOPICS_BY_MODULE = {
    1: [
        {
            "id": 1009,
            "slug": "c-operators-control-flow",
            "name": "Bitwise Operators, Branching & Loops in C",
            "order": 3,
            "difficulty": "beginner",
            "icon": "🔀",
            "subtopics": [
                "Bitwise AND (&), OR (|), XOR (^), Shift (<<, >>) & Hardware Masks",
                "Short-Circuit Evaluation & Operator Precedence Traps",
                "Switch-Case Jump Tables vs If-Else Chains",
                "Deterministic For, While & Do-While Control Loops",
            ],
            "learning_objectives": [
                "Use bitwise masks to set, clear, toggle, and test individual hardware register bits",
                "Understand how C compilers compile dense `switch` statements into O(1) jump tables",
                "Avoid assignment-in-condition (`if (x = 5)`) and signed shift undefined behavior",
            ],
            "lesson_content": {
                "introduction": (
                    "In ANSI C, control flow and bitwise operators map almost 1-to-1 onto CPU assembly instructions (`CMP`, `JMP`, "
                    "`AND`, `SHL`). Unlike high-level scripting languages where booleans are heap objects, C represents truth directly "
                    "as integer zero (`0` = false) versus non-zero (`!= 0` = true).\n\n"
                    "Bitwise operators let firmware, driver, and systems programmers pack 8–64 boolean status flags into a single CPU "
                    "register and manipulate hardware ports without wasting a single byte of RAM."
                ),
                "explanation": """### 1. Hardware Bitwise Manipulation
Every C systems programmer memorizes the four canonical bit operations on register `reg` at bit position `k`:
- **Set bit `k`**: `reg |= (1U << k);`
- **Clear bit `k`**: `reg &= ~(1U << k);`
- **Toggle bit `k`**: `reg ^= (1U << k);`
- **Check bit `k`**: `bool is_set = (reg & (1U << k)) != 0;`

Notice the `1U` (unsigned literal)! Left-shifting a signed `1` into the sign bit causes Undefined Behavior in C11.

### 2. `switch` Jump Tables vs `if / else if`
When a `switch` statement checks contiguous integer constants (`0..7`), GCC/Clang emits an **$O(1)$ jump table** in `.rodata` instead of $O(N)$ linear branch comparisons—dramatically reducing CPU branch mispredictions!

### 3. Common Pitfalls & Undefined Behavior
1. **Missing `break;` in `switch`**: Causes silent fall-through into the next `case`.
2. **Writing `if (status = 0)` instead of `if (status == 0)`**: Assigns `0` and always evaluates false! Write `0 == status` (Yoda condition) or enable `-Wall -Werror`.

### 4. Interview Viva Q&As
**Q1: Why is `unsigned int` preferred for bit shifting?**  
Right-shifting negative signed numbers is implementation-defined (arithmetic vs logical shift), and shifting into the sign bit is undefined behavior. Unsigned types have completely deterministic bit-shift rules.
""",
                "examples": [
                    {
                        "title": "Embedded Hardware Flag Packing with Bitwise Masks",
                        "code": """#include <stdio.h>
#include <stdint.h>

#define FLAG_POWER   (1U << 0)
#define FLAG_READY   (1U << 1)
#define FLAG_ERROR   (1U << 2)

int main(void) {
    uint8_t status_reg = 0;
    status_reg |= (FLAG_POWER | FLAG_READY);
    printf("Register after boot: 0x%02X\\n", status_reg);

    // Toggle READY off, set ERROR
    status_reg &= ~FLAG_READY;
    status_reg |= FLAG_ERROR;
    printf("Error active? %s\\n", (status_reg & FLAG_ERROR) ? "YES" : "NO");
    return 0;
}""",
                        "expected_output": """Register after boot: 0x03
Error active? YES""",
                        "explanation": "Packs independent boolean hardware signals into a single 1-byte `uint8_t` register."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which C expression clears bit 3 of an unsigned integer `flags` without affecting other bits?",
                        "options": ["flags |= (1U << 3)", "flags &= ~(1U << 3)", "flags ^= (1U << 3)", "flags >>= 3"],
                        "correct_index": 1,
                        "explanation": "`~(1U << 3)` creates a mask with 0 at bit 3 and 1 everywhere else; bitwise AND clears only bit 3."
                    },
                    {
                        "question": "What happens in C if you omit `break;` at the end of a `case` block?",
                        "options": ["Compiler error", "Loop exits", "Execution falls through into subsequent cases", "Undefined crash"],
                        "correct_index": 2,
                        "explanation": "C `switch` cases fall through by default unless terminated by `break;` or `return;`."
                    }
                ],
            },
        }
    ],
    2: [
        {
            "id": 1010,
            "slug": "c-arrays-strings-safety",
            "name": "Contiguous Arrays, C-Strings & Bounds Safety",
            "order": 5,
            "difficulty": "beginner",
            "icon": "🧵",
            "subtopics": [
                "Array-to-Pointer Decay (`arr[i] == *(arr + i)`)",
                "Null-Terminated Strings (`'\\0'`) & `strlen` O(N) Scan Cost",
                "Buffer Overflow Vulnerabilities (`gets`, `strcpy`) vs `snprintf` / `strncpy`",
                "Multi-Dimensional Row-Major Cache Traversal",
            ],
            "learning_objectives": [
                "Explain why C arrays decay to pointers when passed to functions (losing `sizeof` length)",
                "Eliminate buffer overflows by replacing `strcpy`/`gets` with bounded `snprintf`",
                "Traverse 2D arrays in row-major order to maximize CPU L1 cache hits",
            ],
            "lesson_content": {
                "introduction": (
                    "C has no built-in `string` class or bounds-checked `List`. Instead, strings are raw arrays of `char` terminated by "
                    "a null byte `'\\0'`, and arrays are contiguous slabs of memory.\n\n"
                    "Because C performs **zero runtime bounds checks**, writing past the end of an array (`buf[len] = 'x'`) corrupts adjacent "
                    "stack return addresses—the exact root cause of classic security exploits (buffer overflows)."
                ),
                "explanation": """### 1. Null-Terminated Strings & Shlemiel's O(N²) Trap
Every call to `strlen(s)` linearly scans bytes until hitting `'\\0'`. Writing `for (size_t i = 0; i < strlen(s); i++)` turns an $O(N)$ loop into $O(N^2)$ unless hoisted!

### 2. Safe Bounded String Operations
| Unsafe Function | Safe Replacement | Why? |
|---|---|---|
| `gets(buf)` | `fgets(buf, sizeof(buf), stdin)` | `gets` never knows buffer capacity; removed in C11 |
| `strcpy(dst, src)` | `snprintf(dst, sizeof(dst), "%s", src)` | `snprintf` guarantees `'\\0'` termination and truncation safety |
| `sprintf(dst, ...)` | `snprintf(dst, sizeof(dst), ...)` | Prevents arbitrary stack smashing |

### 3. Row-Major 2D Memory Layout
In C, `int mat[3][4]` stores row 0 completely before row 1. Iterating `mat[r][c]` sequentially reads consecutive cache lines; iterating `mat[c][r]` causes constant CPU cache misses!
""",
                "examples": [
                    {
                        "title": "Safe Bounded String Formatting with snprintf",
                        "code": """#include <stdio.h>
#include <string.h>

int main(void) {
    char buffer[16];
    const char *long_name = "SystemsEngineeringArchitecture";

    int written = snprintf(buffer, sizeof(buffer), "%s", long_name);
    printf("Safe Buffer: '%s' (needed %d chars)\\n", buffer, written);
    return 0;
}""",
                        "expected_output": """Safe Buffer: 'SystemsEngineer' (needed 30 chars)""",
                        "explanation": "`snprintf` truncates safely at `sizeof(buffer) - 1` and always writes the trailing `'\\0'` null terminator."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why does `sizeof(arr)` return pointer size (8 bytes on 64-bit) inside a function receiving `int arr[]`?",
                        "options": [
                            "Arrays decay to pointers when passed as function arguments",
                            "C compresses arrays to 8 bytes",
                            "Compiler bug",
                            "Arrays are heap allocated"
                        ],
                        "correct_index": 0,
                        "explanation": "In C function parameters, `int arr[]` is identical to `int *arr`; always pass `size_t len` separately."
                    }
                ],
            },
        },
        {
            "id": 1011,
            "slug": "c-stack-heap-valgrind",
            "name": "Stack vs Heap Lifetimes & Leak Detection",
            "order": 6,
            "difficulty": "intermediate",
            "icon": "🛡️",
            "subtopics": [
                "Stack Frame Destruction & Returning Dangling Local Pointers",
                "Heap Ownership Contracts & Double-Free Undefined Behavior",
                "Detecting Leaks & Use-After-Free with AddressSanitizer (`-fsanitize=address`)",
                "Defensive Macro Patterns (`FREE_SAFE(ptr)`)",
            ],
            "learning_objectives": [
                "Spot dangling pointers returned from local stack frames immediately",
                "Enforce clear malloc/free ownership rules across module boundaries",
                "Use `-fsanitize=address,undefined` (ASan/UBSan) to catch memory corruption cleanly",
            ],
            "lesson_content": {
                "introduction": (
                    "Manual memory management gives C predictable latency, but two bugs haunt systems codebases: **Memory Leaks** "
                    "(forgetting `free()`) and **Use-After-Free / Dangling Pointers** (reading memory whose stack frame already exited or "
                    "whose heap block was freed).\n\n"
                    "Modern C toolchains pair disciplined ownership rules with **AddressSanitizer (`-fsanitize=address`)**, halting the "
                    "program with exact stack traces the moment 1 illegal byte is touched."
                ),
                "explanation": """### 1. The Four Classic C Memory Bugs
1. **Dangling Stack Return**: Returning `&local_var` returns an address whose stack frame gets overwritten on the very next function call.
2. **Double Free**: Calling `free(p); free(p);` corrupts glibc's `ptmalloc` freelist metadata! Always set `p = NULL;` immediately after freeing (`free(NULL)` is guaranteed safe no-op).
3. **Use-After-Free (UAF)**: Accessing `p->value` after `free(p)`—critical security vulnerability in browsers and kernels.
4. **Memory Leak**: Losing the last pointer to heap memory before calling `free()`, exhausting RAM in long-running daemons.

### 2. Defensive Ownership Pattern
Every C API allocating heap memory must document: **Who owns the pointer and calls `free()`?**
""",
                "examples": [
                    {
                        "title": "Safe Heap Ownership & Nullification Pattern",
                        "code": """#include <stdio.h>
#include <stdlib.h>

#define SAFE_FREE(p) do { free(p); (p) = NULL; } while (0)

int *create_sequence(size_t n) {
    int *arr = calloc(n, sizeof(int));
    if (!arr) return NULL;
    for (size_t i = 0; i < n; i++) arr[i] = (int)(i * 10);
    return arr; // Ownership transferred to caller
}

int main(void) {
    int *seq = create_sequence(4);
    if (!seq) return 1;
    printf("seq[3] = %d\\n", seq[3]);
    SAFE_FREE(seq);
    SAFE_FREE(seq); // Safe no-op because seq is NULL!
    return 0;
}""",
                        "expected_output": """seq[3] = 30""",
                        "explanation": "Nullifying pointers inside `SAFE_FREE` prevents accidental double-free corruption."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens if you call `free(NULL)` in standard ANSI C?",
                        "options": ["Segmentation fault", "Undefined behavior", "Guaranteed safe no-op", "Memory leak"],
                        "correct_index": 2,
                        "explanation": "The C standard explicitly specifies that `free(NULL)` performs no action and is completely safe."
                    }
                ],
            },
        }
    ],
    3: [
        {
            "id": 1012,
            "slug": "c-linked-lists-dsa",
            "name": "Linked Lists, Stacks & Pointer-to-Pointer Mutation",
            "order": 8,
            "difficulty": "intermediate",
            "icon": "🔗",
            "subtopics": [
                "Self-Referential `struct Node` Definitions",
                "Head Insertion & Deletion Using Double Pointers (`Node **head`)",
                "O(1) Intrusive Linked Lists (Linux Kernel `list_head` Style)",
                "Freeing Recursive Data Structures Without Leaks",
            ],
            "learning_objectives": [
                "Build singly and doubly linked lists cleanly using `malloc` and `free`",
                "Use `Node **head_ref` double pointers to mutate the head pointer without special-case branching",
                "Deallocate entire linked lists cleanly in linear O(N) time",
            ],
            "lesson_content": {
                "introduction": (
                    "While arrays require contiguous memory and $O(N)$ shifting on middle insertions, **Linked Lists** allocate nodes "
                    "dynamically and stitch them together using heap pointers—allowing $O(1)$ insertion and deletion anywhere when you hold "
                    "a node pointer.\n\n"
                    "Mastering **double pointers (`Node **`)** in C is a classic milestone: it eliminates special-case `if (prev == NULL)` "
                    "branches by pointing directly at the pointer variable (`&head` or `&curr->next`) that holds a node's address."
                ),
                "explanation": """### 1. Why Double Pointers (`Node **`) Clean Up Linked Lists
Linus Torvalds famously called deleting nodes via indirect pointer-to-pointer (`Node **pp = &head;`) **"good taste in C"**:
```c
void remove_val(Node **pp, int target) {
    while (*pp && (*pp)->data != target) {
        pp = &((*pp)->next);
    }
    if (*pp) {
        Node *victim = *pp;
        *pp = victim->next;
        free(victim);
    }
}
```
Notice there is **NO special `if (head == victim)` case**—both head removal and middle removal mutate `*pp` identically!
""",
                "examples": [
                    {
                        "title": "Clean Linked List Insertion & Teardown",
                        "code": """#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    int data;
    struct Node *next;
} Node;

void push_front(Node **head, int val) {
    Node *n = malloc(sizeof(Node));
    if (!n) return;
    n->data = val;
    n->next = *head;
    *head = n;
}

int main(void) {
    Node *head = NULL;
    push_front(&head, 30);
    push_front(&head, 20);
    push_front(&head, 10);
    for (Node *c = head; c; c = c->next) printf("%d -> ", c->data);
    printf("NULL\\n");
    while (head) { Node *tmp = head; head = head->next; free(tmp); }
    return 0;
}""",
                        "expected_output": """10 -> 20 -> 30 -> NULL""",
                        "explanation": "Demonstrates double-pointer head insertion and leak-free node teardown."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why does `push_front(Node **head, int val)` take a `Node **` instead of `Node *`?",
                        "options": [
                            "To allocate twice as much memory",
                            "So it can modify the caller's `head` pointer variable directly",
                            "C doesn't allow single pointers in structs",
                            "To sort the list automatically"
                        ],
                        "correct_index": 1,
                        "explanation": "C passes arguments by value; modifying the caller's pointer requires passing the address of that pointer (`Node **`)."
                    }
                ],
            },
        },
        {
            "id": 1013,
            "slug": "c-function-pointers-callbacks",
            "name": "Function Pointers, Typedefs & Generic Callbacks",
            "order": 9,
            "difficulty": "intermediate",
            "icon": "🎛️",
            "subtopics": [
                "Code Addresses in the `.text` Segment & Function Pointer Syntax",
                "Clean Type Aliases (`typedef int (*Comparator)(const void*, const void*);`)",
                "Building Polymorphic Dispatch Tables & Plugins in C",
                "Generic Algorithms Using `void*` + `qsort()`",
            ],
            "learning_objectives": [
                "Read and write clean C function pointer declarations using `typedef`",
                "Implement generic sorting callbacks compatible with C's standard `qsort()`",
                "Design state machines and CLI command routers with $O(1)$ function-pointer tables",
            ],
            "lesson_content": {
                "introduction": (
                    "C does not have classes or lambdas, yet the Linux kernel's Virtual File System (VFS) achieves clean object-oriented "
                    "polymorphism across dozens of filesystems (`ext4`, `tmpfs`, `procfs`) using **structs of function pointers** (`file_operations`).\n\n"
                    "Every function lives at a memory address in the `.text` segment. Storing that address in a function pointer enables "
                    "callbacks, event loops, `qsort` comparators, and driver plugin architectures."
                ),
                "explanation": """### 1. Polymorphism Without Classes in C
By combining a `struct` with function pointers (`int (*read)(void*, size_t);`) and generic `const void *` context pointers, C achieves zero-overhead dynamic dispatch identical to C++ virtual tables, under explicit programmer control!
""",
                "examples": [
                    {
                        "title": "Generic Array Sorting via Function Pointer Callback (qsort)",
                        "code": """#include <stdio.h>
#include <stdlib.h>

int cmp_desc(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (y > x) - (y < x); // Safe overflow-free comparison
}

int main(void) {
    int scores[] = {42, 99, 15, 78, 91};
    size_t n = sizeof(scores) / sizeof(scores[0]);
    qsort(scores, n, sizeof(int), cmp_desc);
    for (size_t i = 0; i < n; i++) printf("%d ", scores[i]);
    printf("\\n");
    return 0;
}""",
                        "expected_output": """99 91 78 42 15""",
                        "explanation": "`qsort` calls `cmp_desc` via function pointer without knowing the element type at compile time."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why should a `qsort` integer comparator return `(a > b) - (a < b)` instead of `a - b`?",
                        "options": [
                            "It is shorter",
                            "Subtracting large negative and positive ints can trigger signed integer overflow",
                            "`a - b` does not compile in C",
                            "To return floats"
                        ],
                        "correct_index": 1,
                        "explanation": "`INT_MIN - 1` overflows signed 32-bit `int` (Undefined Behavior), whereas `(a > b) - (a < b)` never overflows."
                    }
                ],
            },
        }
    ],
    4: [
        {
            "id": 1014,
            "slug": "c-binary-files-random-access",
            "name": "Binary Files, Struct Serialization & fseek",
            "order": 11,
            "difficulty": "intermediate",
            "icon": "💾",
            "subtopics": [
                "Text (`\"r\"`, `\"w\"`) vs Binary (`\"rb\"`, `\"wb\"`) Stream Modes",
                "Zero-Parsing Struct Serialization via `fread()` and `fwrite()`",
                "Random Access Seeking (`fseek`, `ftell`, `rewind`) for Database Pages",
                "Handling Endianness & Struct Padding Across Network/Disk Boundaries",
            ],
            "learning_objectives": [
                "Persist and load binary records cleanly with `fwrite()` and `fread()`",
                "Jump directly to arbitrary byte offsets in multi-gigabyte files using `fseek()`",
                "Avoid binary portability bugs caused by compiler struct padding",
            ],
            "lesson_content": {
                "introduction": (
                    "Databases like SQLite and Redis store data in binary formats rather than verbose text so records take fixed "
                    "byte widths and can be jumped to in $O(1)$ time with `fseek()`.\n\n"
                    "In C, `fwrite(&record, sizeof(Record), 1, fp)` writes raw RAM bytes straight to buffered streams without CSV/JSON "
                    "parsing overhead—provided you control struct packing and check `fread()` return counts carefully."
                ),
                "explanation": """### 1. Random-Access O(1) Record Lookup
If every fixed-size `StudentRecord` occupies `sizeof(StudentRecord)` bytes, jumping directly to record `#k` requires no linear scan:
```c
fseek(fp, (long)(k * sizeof(StudentRecord)), SEEK_SET);
fread(&rec, sizeof(StudentRecord), 1, fp);
```
Always check `fwrite()`/`fread()` return counts (`!= 1` signals EOF or I/O error via `ferror(fp)`).
""",
                "examples": [
                    {
                        "title": "Writing & Reading Binary Telemetry Records",
                        "code": """#include <stdio.h>
#include <stdint.h>

typedef struct {
    uint32_t id;
    double score;
} Record;

int main(void) {
    Record r1 = {101, 96.5};
    printf("Binary record size: %zu bytes (id=%u, score=%.1f)\\n",
           sizeof(Record), r1.id, r1.score);
    return 0;
}""",
                        "expected_output": """Binary record size: 16 bytes (id=101, score=96.5)""",
                        "explanation": "Shows alignment sizing (`uint32_t` + 4B padding + 8B `double` = 16 bytes) important before binary serialization."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which `fopen` mode should always be used when reading/writing raw struct bytes?",
                        "options": ["\"r\" / \"w\"", "\"rb\" / \"wb\"", "\"rt\" / \"wt\"", "\"a\""],
                        "correct_index": 1,
                        "explanation": "Binary modes (`\"rb\"`, `\"wb\"`) prevent Windows/OS newline (`\\n` ↔ `\\r\\n`) translation from corrupting raw bytes."
                    }
                ],
            },
        },
        {
            "id": 1015,
            "slug": "c-preprocessor-build-systems",
            "name": "Preprocessor Macros, Header Guards & Makefiles",
            "order": 12,
            "difficulty": "intermediate",
            "icon": "🛠️",
            "subtopics": [
                "The 4 C Compilation Stages: Preprocess -> Compile -> Assemble -> Link",
                "Include Guards (`#ifndef ... #define`) & Avoiding Multiple Definition Errors",
                "Function-Like Macros & The Double-Evaluation Trap (`MAX(x++, y++)`)",
                "Modular Compilation with `.h` Headers, `.c` Translation Units & Makefiles",
            ],
            "learning_objectives": [
                "Trace preprocessing, compilation, assembly, and linking independently with `gcc` flags",
                "Write safe multi-statement macros using `do { ... } while (0)` and header include guards",
                "Structure multi-file C projects cleanly with `.h` interfaces and `.c` implementations",
            ],
            "lesson_content": {
                "introduction": (
                    "Large C programs span hundreds of `.c` files compiled independently into `.o` object files before the linker (`ld`) "
                    "stitches symbols together.\n\n"
                    "Before the compiler ever sees C code, the **C Preprocessor (`cpp`)** performs pure textual substitution—expanding "
                    "`#include`, `#define`, and `#ifdef` directives. Understanding preprocessor pitfalls avoids baffling macro expansion bugs."
                ),
                "explanation": """### 1. Why Every Expression Macro Needs Full Parentheses
Writing `#define SQUARE(x) x * x` breaks horribly when called as `SQUARE(1 + 2)` → `1 + 2 * 1 + 2` = `5` instead of `9`!
Even `#define MAX(a, b) ((a) > (b) ? (a) : (b))` evaluates `a` twice if called with `MAX(x++, y)`. Use `static inline` functions whenever possible!
""",
                "examples": [
                    {
                        "title": "Header Guard & Safe Static Inline Alternative to Macros",
                        "code": """#ifndef MATH_UTILS_H
#define MATH_UTILS_H

#include <stdio.h>

static inline int safe_max(int a, int b) {
    return (a > b) ? a : b;
}

int main(void) {
    int x = 5, y = 8;
    printf("Max of %d and %d is %d\\n", x, y, safe_max(x++, y));
    printf("x incremented cleanly once: %d\\n", x);
    return 0;
}
#endif""",
                        "expected_output": """Max of 5 and 8 is 8
x incremented cleanly once: 6""",
                        "explanation": "`static inline` gives zero function-call overhead like macros while guaranteeing type checking and single argument evaluation."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why are `#ifndef MY_HEADER_H / #define MY_HEADER_H / #endif` guards placed inside `.h` files?",
                        "options": [
                            "To compress binary size",
                            "To prevent duplicate declarations when a header is included multiple times",
                            "To enable optimization flags",
                            "To allocate heap memory"
                        ],
                        "correct_index": 1,
                        "explanation": "Include guards ensure header definitions are processed at most once per `.c` translation unit."
                    }
                ],
            },
        }
    ],
    5: [
        {
            "id": 1016,
            "slug": "c-condition-variables-semaphores",
            "name": "Condition Variables & Bounded Producer-Consumer Queues",
            "order": 14,
            "difficulty": "advanced",
            "icon": "🚦",
            "subtopics": [
                "Busy-Waiting vs Kernel Sleep with `pthread_cond_wait()`",
                "Spurious Wakeups & Why Predicate Checks MUST Use `while`, Not `if`",
                "Bounded Ring-Buffer Producer-Consumer Architecture",
                "POSIX Semaphores (`sem_wait`, `sem_post`)",
            ],
            "learning_objectives": [
                "Eliminate 100% CPU spin-waits using mutex-paired `pthread_cond_t` condition variables",
                "Guard every `pthread_cond_wait()` inside a `while (!condition)` loop against spurious wakeups",
                "Design thread-safe fixed-capacity work queues for server thread pools",
            ],
            "lesson_content": {
                "introduction": (
                    "Spinning in a tight `while (!queue_ready) {}` loop burns 100% of a CPU core doing nothing. Real systems kernels "
                    "put waiting threads to sleep with zero CPU usage and wake them only when another thread produces work.\n\n"
                    "In POSIX C, **`pthread_cond_wait(&cond, &mutex)`** atomically unlocks the mutex and suspends the thread—then "
                    "re-acquires the mutex before returning when signaled."
                ),
                "explanation": """### 1. The Golden Rule: Always Wait in a `while` Loop!
Because POSIX allows **spurious wakeups** (a sleeping thread can wake up even when no signal was sent, or another consumer grabbed the item first), NEVER write `if (count == 0) pthread_cond_wait(...)`. Always write:
```c
pthread_mutex_lock(&lock);
while (count == 0) {
    pthread_cond_wait(&not_empty, &lock);
}
// Safe to consume here while holding lock!
```
""",
                "examples": [
                    {
                        "title": "Thread-Safe Bounded Queue Signal Pattern",
                        "code": """#include <stdio.h>
#include <pthread.h>

pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
int ready = 0;

void *worker(void *arg) {
    pthread_mutex_lock(&mtx);
    while (!ready) pthread_cond_wait(&cv, &mtx);
    printf("[Worker] Received work signal safely!\\n");
    pthread_mutex_unlock(&mtx);
    return NULL;
}

int main(void) {
    pthread_t t;
    pthread_create(&t, NULL, worker, NULL);
    pthread_mutex_lock(&mtx);
    ready = 1;
    pthread_cond_signal(&cv);
    pthread_mutex_unlock(&mtx);
    pthread_join(t, NULL);
    return 0;
}""",
                        "expected_output": """[Worker] Received work signal safely!""",
                        "explanation": "Protects shared `ready` flag with a mutex and avoids busy-waiting via `pthread_cond_wait`."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why must `pthread_cond_wait` always be placed inside a `while` loop checking the condition?",
                        "options": [
                            "To lock two mutexes",
                            "To guard against spurious wakeups and stolen conditions by competing threads",
                            "Because `if` statements aren't allowed in pthreads",
                            "To increase CPU usage"
                        ],
                        "correct_index": 1,
                        "explanation": "Spurious wakeups or another thread consuming the resource before this thread re-acquires the mutex require re-testing the condition."
                    }
                ],
            },
        },
        {
            "id": 1017,
            "slug": "c-deadlocks-atomics",
            "name": "Deadlock Prevention & C11 Lock-Free Atomics",
            "order": 15,
            "difficulty": "advanced",
            "icon": "⚛️",
            "subtopics": [
                "Coffman's 4 Necessary Conditions for Deadlock",
                "Global Lock Ordering Hierarchy to Guarantee Deadlock Freedom",
                "C11 `<stdatomic.h>`: Hardware Compare-And-Swap (`atomic_fetch_add`)",
                "Memory Ordering Models (`memory_order_relaxed`, `acquire`/`release`, `seq_cst`)",
            ],
            "learning_objectives": [
                "Prevent multi-lock AB-BA deadlocks mathematically via canonical lock ordering",
                "Use C11 `_Atomic` variables for contention-free counters and flags",
                "Understand CPU store buffers and acquire-release synchronization semantics",
            ],
            "lesson_content": {
                "introduction": (
                    "When Thread 1 locks Mutex A then waits for Mutex B, while Thread 2 holds Mutex B and waits for Mutex A, both freeze "
                    "forever in a **deadlock**. Meanwhile, wrapping simple shared counters in full OS mutexes adds unnecessary kernel overhead.\n\n"
                    "C11 introduced **`<stdatomic.h>`**, exposing single-instruction CPU hardware atomics (`LOCK XADD`, `CMPXCHG`) directly in portable C."
                ),
                "explanation": """### 1. Breaking Circular Wait with Lock Ordering
If every thread across your codebase acquires multiple locks strictly in ascending address/ID order (`if (lockA < lockB) { lock(lockA); lock(lockB); }`), a circular dependency cycle is **mathematically impossible**.

### 2. Mutexes vs C11 Atomics
- **`pthread_mutex_t`**: Required when updating multiple related fields atomically or blocking/sleeping.
- **`_Atomic size_t` (`stdatomic.h`)**: Ideal for telemetry counters, reference counts, and lock-free flags—executes directly in hardware cache-coherency protocol (`MESI`).
""",
                "examples": [
                    {
                        "title": "C11 Hardware Atomic Telemetry Counter",
                        "code": """#include <stdio.h>
#include <stdatomic.h>

int main(void) {
    atomic_int hits = 0;
    atomic_fetch_add(&hits, 1);
    atomic_fetch_add(&hits, 41);
    printf("Lock-free Atomic Total: %d\\n", atomic_load(&hits));
    return 0;
}""",
                        "expected_output": """Lock-free Atomic Total: 42""",
                        "explanation": "`atomic_fetch_add` executes as a single atomic CPU instruction with zero data races."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which practical technique guarantees two threads never suffer an AB-BA mutex deadlock?",
                        "options": [
                            "Calling `sleep(1)` before locking",
                            "Acquiring locks strictly in a fixed global order (e.g., sorted by lock ID/address)",
                            "Using `printf` inside the critical section",
                            "Casting mutexes to `void*`"
                        ],
                        "correct_index": 1,
                        "explanation": "Strict total lock ordering breaks Coffman's 'Circular Wait' condition, making cycles impossible."
                    }
                ],
            },
        }
    ],
    6: [
        {
            "id": 1018,
            "slug": "c-udp-dns-byteorder",
            "name": "UDP Datagrams, DNS & Network Byte Order",
            "order": 17,
            "difficulty": "advanced",
            "icon": "📡",
            "subtopics": [
                "TCP Connection-Oriented Streams vs UDP Stateless Datagrams",
                "Network Byte Order (Big-Endian) Conversions: `htons`, `htonl`, `ntohs`",
                "Modern Dual-Stack IPv4/IPv6 DNS Resolution via `getaddrinfo()`",
                "Packet Framing Boundaries & Partial `recv()` Handling",
            ],
            "learning_objectives": [
                "Never send multi-byte host integers over a socket without `htons()` / `htonl()`",
                "Resolve hostnames portably across IPv4 and IPv6 using `getaddrinfo()`",
                "Handle TCP byte-stream fragmentation cleanly inside loops",
            ],
            "lesson_content": {
                "introduction": (
                    "Little-endian x86 CPUs store port `8080` (`0x1F90`) in memory backwards (`0x90, 0x1F`), whereas internet protocols "
                    "expect **Big-Endian (Network Byte Order)**. Sending raw host bytes breaks immediately across architectures.\n\n"
                    "Meanwhile, TCP is a continuous byte stream (no message boundaries—one `send()` of 1000 bytes may arrive across three `recv()` calls), "
                    "whereas UDP preserves datagram boundaries at the expense of reliability."
                ),
                "explanation": """### 1. Byte-Order Conversion Functions
| Function | Direction | Width |
|---|---|---|
| `htons()` | Host to Network Short | 16-bit (Ports) |
| `htonl()` | Host to Network Long | 32-bit (IPv4 Addresses / Headers) |
| `ntohs()` | Network to Host Short | 16-bit |
| `ntohl()` | Network to Host Long | 32-bit |
""",
                "examples": [
                    {
                        "title": "Inspecting Host vs Network Byte Order",
                        "code": """#include <stdio.h>
#include <stdint.h>

uint16_t swap16(uint16_t v) { return (uint16_t)((v >> 8) | (v << 8)); }

int main(void) {
    uint16_t port = 8080; // 0x1F90
    printf("Host port: %u (0x%04X) | Swapped Network Order: 0x%04X\\n",
           port, port, swap16(port));
    return 0;
}""",
                        "expected_output": """Host port: 8080 (0x1F90) | Swapped Network Order: 0x901F""",
                        "explanation": "Shows byte-swapping `0x1F90` into big-endian transmission order cleanly."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which byte order do standard TCP/IP headers and port numbers use on the wire?",
                        "options": ["Little-Endian", "Big-Endian (Network Byte Order)", "UTF-8", "Two's Complement"],
                        "correct_index": 1,
                        "explanation": "Internet protocols standardize on Big-Endian (Network Byte Order) via `htons()` and `htonl()`."
                    }
                ],
            },
        },
        {
            "id": 1019,
            "slug": "c-processes-signals-ipc",
            "name": "Process Forking, Signals & POSIX IPC Pipes",
            "order": 18,
            "difficulty": "advanced",
            "icon": "🔱",
            "subtopics": [
                "Copy-on-Write Process Cloning with `fork()`, `execvp()` & `waitpid()`",
                "Preventing Zombie Processes & Graceful Shutdown (`SIGINT`, `SIGTERM`)",
                "Unidirectional Kernel Buffers with `pipe()` & File Descriptor Redirection (`dup2`)",
                "Shared Memory (`shm_open` + `mmap`) for Zero-Copy IPC",
            ],
            "learning_objectives": [
                "Understand Copy-on-Write (`CoW`) memory semantics when `fork()` duplicates a process",
                "Reap child exit codes cleanly with `waitpid()` to prevent zombie process leaks",
                "Build shell pipelines conceptually using `pipe()` and `dup2()`",
            ],
            "lesson_content": {
                "introduction": (
                    "Every UNIX shell command pipeline (`ls | grep py`) relies on three legendary C system calls: `pipe()`, `fork()`, and "
                    "`dup2()`. Because `fork()` uses **Copy-on-Write (CoW)** virtual page tables, duplicating a 2 GB server process completes "
                    "in microseconds without copying RAM until a process actually modifies a page!"
                ),
                "explanation": """### 1. How a UNIX Shell Runs `cmd1 | cmd2`
1. Create kernel pipe buffer (`int fd[2]; pipe(fd);`).
2. `fork()` child 1 -> `dup2(fd[1], STDOUT_FILENO); close(...)` -> `execvp(cmd1)`.
3. `fork()` child 2 -> `dup2(fd[0], STDIN_FILENO); close(...)` -> `execvp(cmd2)`.
4. Parent closes both ends and calls `waitpid()` so children never become `<defunct>` zombies!
""",
                "examples": [
                    {
                        "title": "Conceptual Fork Return Value Dispatcher",
                        "code": """#include <stdio.h>

void simulate_fork_branch(int pid_result) {
    if (pid_result < 0) {
        printf("[ERROR] fork() failed\\n");
    } else if (pid_result == 0) {
        printf("[CHILD] pid_result == 0 -> Executing worker payload!\\n");
    } else {
        printf("[PARENT] pid_result == %d -> Tracking child PID\\n", pid_result);
    }
}

int main(void) {
    simulate_fork_branch(0);
    simulate_fork_branch(4821);
    return 0;
}""",
                        "expected_output": """[CHILD] pid_result == 0 -> Executing worker payload!
[PARENT] pid_result == 4821 -> Tracking child PID""",
                        "explanation": "In POSIX, `fork()` returns twice: `0` in the newly spawned child and the child's positive PID in the parent."
                    }
                ],
                "quizzes": [
                    {
                        "question": "In POSIX C, what value does `fork()` return inside the newly created CHILD process?",
                        "options": ["-1", "0", "The parent's PID", "1"],
                        "correct_index": 1,
                        "explanation": "`fork()` returns `0` to the child process and the child's positive PID to the parent process."
                    }
                ],
            },
        }
    ],
    7: [
        {
            "id": 1020,
            "slug": "c-cache-locality-simd",
            "name": "CPU Cache Locality, Struct-of-Arrays & SIMD",
            "order": 20,
            "difficulty": "advanced",
            "icon": "🚀",
            "subtopics": [
                "L1/L2/L3 CPU Cache Hierarchy & 64-Byte Cache Lines",
                "Array-of-Structs (AoS) vs Struct-of-Arrays (SoA) Data-Oriented Design",
                "Eliminating False Sharing Across Multi-Core Threads (`alignas(64)`)",
                "Auto-Vectorization & `restrict` Pointer Aliasing Hints",
            ],
            "learning_objectives": [
                "Contrast main RAM latency (~100 ns) with L1 cache hits (~1 ns)",
                "Reorganize hot loops from AoS to SoA for 5×–20× memory throughput gains",
                "Use C99 `restrict` to unlock compiler SIMD vectorization",
            ],
            "lesson_content": {
                "introduction": (
                    "Modern CPUs execute instructions faster than main DRAM can feed them—a single RAM cache miss wastes ~200–300 CPU "
                    "clock cycles! Writing fast C isn't about counting instructions; it's about keeping data packed sequentially in **64-byte "
                    "CPU cache lines**.\n\n"
                    "Game engines, HFT trading systems, and scientific kernels use **Data-Oriented Design (Struct-of-Arrays)** and the "
                    "`restrict` keyword so CPUs prefetch data cleanly and execute 4–16 math ops in one SIMD vector instruction."
                ),
                "explanation": """### 1. Data-Oriented Layout: AoS vs SoA
- **AoS (`struct Particle p[N]`)**: When updating only positions (`p[i].x`), dead fields (`color`, `name`, `mass`) pollute the precious 64-byte cache line.
- **SoA (`struct Particles { float *x, *y, *z; }`)**: Loads 16 contiguous `x` floats per cache line, letting AVX2/NEON vectorize loops effortlessly!
""",
                "examples": [
                    {
                        "title": "Restrict-Qualified Vectorizable Hot Loop",
                        "code": """#include <stdio.h>

void add_arrays(size_t n, float * restrict out, const float * restrict a, const float * restrict b) {
    for (size_t i = 0; i < n; i++) {
        out[i] = a[i] + b[i];
    }
}

int main(void) {
    float a[4] = {1.0f, 2.0f, 3.0f, 4.0f};
    float b[4] = {10.0f, 20.0f, 30.0f, 40.0f};
    float out[4];
    add_arrays(4, out, a, b);
    printf("Result: %.0f %.0f %.0f %.0f\\n", out[0], out[1], out[2], out[3]);
    return 0;
}""",
                        "expected_output": """Result: 11 22 33 44""",
                        "explanation": "C99 `restrict` promises pointers never overlap, enabling the compiler to emit packed SIMD instructions."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Approximately how wide is a standard cache line on modern x86_64 and Apple Silicon CPUs?",
                        "options": ["4 bytes", "16 bytes", "64 bytes", "4096 bytes"],
                        "correct_index": 2,
                        "explanation": "Modern CPUs transfer memory between DRAM and caches in 64-byte cache lines."
                    }
                ],
            },
        },
        {
            "id": 1021,
            "slug": "c-embedded-state-machines",
            "name": "Embedded State Machines & Defensive C Standards",
            "order": 21,
            "difficulty": "advanced",
            "icon": "🎛️",
            "subtopics": [
                "Finite State Machines (FSM) via Enum States & Dispatch Tables",
                "The `volatile` Keyword for Memory-Mapped Hardware Registers",
                "MISRA-C / CERT-C Reliability Rules & Compiler Warnings (`-Wall -Wextra -Werror`)",
                "Zero-Allocation Ring Buffers for Interrupt Service Routines",
            ],
            "learning_objectives": [
                "Model deterministic protocol parsers and robotics controllers as explicit Finite State Machines",
                "Explain accurately what `volatile` prevents (compiler caching) and what it does NOT provide (atomicity)",
                "Write deterministic bounded-memory C suitable for aerospace, automotive, and IoT",
            ],
            "lesson_content": {
                "introduction": (
                    "In automotive braking controllers, pacemakers, and spacecraft flight computers, dynamic heap `malloc()` is banned "
                    "because heap fragmentation could stall allocation mid-flight. Instead, systems rely on **pre-allocated ring buffers** "
                    "and **Finite State Machines (FSM)**.\n\n"
                    "Meanwhile, reading memory-mapped hardware I/O registers requires **`volatile`**, preventing the optimizer from caching "
                    "a sensor register inside a CPU register across loop iterations."
                ),
                "explanation": """### 1. Hardware Registers & `volatile`
If hardware flips bit 0 of address `0x40001000` asynchronously, `while ((*reg & 1) == 0) {}` would be optimized by GCC into an infinite `while (1)` loop unless `reg` is declared `volatile uint32_t *`!
Note: `volatile` does **not** make multi-threaded access atomic—use `<stdatomic.h>` for threads!
""",
                "examples": [
                    {
                        "title": "Clean Table-Driven Finite State Machine",
                        "code": """#include <stdio.h>

typedef enum { STATE_IDLE, STATE_CONNECTING, STATE_ACTIVE, STATE_ERROR } ConnState;

const char* state_name(ConnState s) {
    static const char *names[] = {"IDLE", "CONNECTING", "ACTIVE", "ERROR"};
    return (s >= 0 && s <= STATE_ERROR) ? names[s] : "UNKNOWN";
}

int main(void) {
    ConnState st = STATE_IDLE;
    printf("Initial: %s -> ", state_name(st));
    st = STATE_CONNECTING;
    printf("%s -> ", state_name(st));
    st = STATE_ACTIVE;
    printf("%s\\n", state_name(st));
    return 0;
}""",
                        "expected_output": """Initial: IDLE -> CONNECTING -> ACTIVE""",
                        "explanation": "Enum-indexed FSM lookup tables guarantee deterministic O(1) transitions with zero heap allocations."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What does the C keyword `volatile` instruct the compiler NOT to do?",
                        "options": [
                            "Do not allocate on heap",
                            "Do not cache or optimize away reads/writes to that memory address",
                            "Do not allow negative values",
                            "Automatically wrap accesses in a mutex"
                        ],
                        "correct_index": 1,
                        "explanation": "`volatile` forces every read and write to touch the actual memory/MMIO address rather than a cached CPU register."
                    }
                ],
            },
        }
    ],
}
