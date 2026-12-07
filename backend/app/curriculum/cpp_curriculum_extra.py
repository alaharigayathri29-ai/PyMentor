# -*- coding: utf-8 -*-
"""
Modern C++20 Curriculum Expansion (14 Additional Topics -> 21 Total C++ Topics across 7 Modules)
IDs 2008..2021 preserve existing 2001..2007 without conflict.
"""

CPP_EXTRA_TOPICS_BY_MODULE = {
    1: [
        {
            "id": 2008,
            "slug": "cpp-references-const-correctness",
            "name": "References, const-Correctness & constexpr",
            "order": 2,
            "difficulty": "beginner",
            "icon": "📐",
            "subtopics": [
                "Lvalue References (`T&`) vs Pointers (`T*`) Semantics",
                "`const T&` Zero-Copy Parameter Passing",
                "`constexpr` & `consteval` Compile-Time Evaluation",
                "`std::string_view` & `std::span` Non-Owning Views (C++17/20)",
            ],
            "learning_objectives": [
                "Pass large objects via `const T&` and `std::string_view` without heap copies",
                "Enforce immutability invariants across APIs via `const` member functions",
                "Offload lookups and math from runtime to compile time with `constexpr`",
            ],
            "lesson_content": {
                "introduction": (
                    "Modern C++ achieves high performance by defaulting to **value semantics** and **zero-copy non-owning views**. "
                    "Passing a `std::string` by value copies heap memory; passing `std::string_view` passes just a `(pointer, length)` pair "
                    "in two CPU registers with zero allocations!\n\n"
                    "Meanwhile, `constexpr` turns the C++ compiler into an evaluation engine—computing lookup tables, hashes, and sizes at "
                    "compile time so runtime execution costs literally 0 instructions."
                ),
                "explanation": """### 1. Parameter Passing Rules in Modern C++
1. Cheap primitives (`int`, `double`, `string_view`, `span`): **Pass by value**.
2. Read-only heavy objects (`std::vector<T>`): **Pass by `const T&`**.
3. Mutating output parameters or sinks: **Pass by `T&`** or return a struct directly (NRVO).
""",
                "examples": [
                    {
                        "title": "Compile-Time constexpr & Zero-Copy string_view",
                        "code": """#include <iostream>
#include <string_view>

constexpr int factorial(int n) {
    return (n <= 1) ? 1 : n * factorial(n - 1);
}

void log_tag(std::string_view tag) {
    std::cout << "[VIEW] " << tag << " (len=" << tag.size() << ")\\n";
}

int main() {
    constexpr int f5 = factorial(5); // Computed at compile time!
    std::cout << "Compile-time 5! = " << f5 << "\\n";
    log_tag("AUTH_OK");
    return 0;
}""",
                        "expected_output": """Compile-time 5! = 120
[VIEW] AUTH_OK (len=7)""",
                        "explanation": "`factorial(5)` evaluates at compile time while `std::string_view` avoids constructing temporary `std::string` objects."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why is `std::string_view` preferred over `const std::string&` for read-only string parameters accepting string literals?",
                        "options": [
                            "It modifies strings in place",
                            "It avoids allocating a temporary heap `std::string` when passed a `const char*` literal",
                            "It supports garbage collection",
                            "It encrypts strings automatically"
                        ],
                        "correct_index": 1,
                        "explanation": "Passing `\"hello\"` to `const std::string&` constructs a temporary `std::string`, whereas `std::string_view` wraps pointer + length directly."
                    }
                ],
            },
        },
        {
            "id": 2009,
            "slug": "cpp-exceptions-expected-safety",
            "name": "Exception Safety Guarantees & std::optional",
            "order": 3,
            "difficulty": "intermediate",
            "icon": "🛡️",
            "subtopics": [
                "Basic, Strong (Commit-or-Rollback) & Nothrow (`noexcept`) Guarantees",
                "Zero-Overhead Failure Modeling with `std::optional<T>` & `std::expected`",
                "How Stack Unwinding Invokes RAII Destructors Automatically",
                "Exception Pitfalls Inside Destructors (`~T() noexcept`)",
            ],
            "learning_objectives": [
                "Design functions meeting Strong Exception Safety and `noexcept` contracts",
                "Use `std::optional` instead of magic sentinel values (`-1` or `nullptr`)",
                "Never allow exceptions to escape C++ destructors",
            ],
            "lesson_content": {
                "introduction": (
                    "When a C++ exception is thrown, the runtime walks up the call stack—**stack unwinding**—and deterministically "
                    "runs the destructor of every RAII object on each exited frame. That guarantees locks unlock and files close cleanly.\n\n"
                    "For expected failures (like missing dictionary keys or invalid user input), Modern C++17+ favors **`std::optional<T>`** "
                    "for explicit type-safe absence without heap-allocated exception paths."
                ),
                "explanation": """### 1. The 3 Exception Safety Guarantees
- **Basic**: No resource leaks; invariants hold even if state changed partially.
- **Strong**: Operation either succeeds completely or leaves state 100% unchanged (commit-or-rollback).
- **Nothrow (`noexcept`)**: Guaranteed never to throw (essential on move constructors so `std::vector` moves rather than copies!).
""",
                "examples": [
                    {
                        "title": "Type-Safe Missing Values with std::optional",
                        "code": """#include <iostream>
#include <optional>
#include <string>

std::optional<int> find_port(std::string_view env) {
    if (env == "prod") return 443;
    if (env == "dev") return 8080;
    return std::nullopt;
}

int main() {
    auto port = find_port("prod");
    std::cout << "Port: " << port.value_or(80) << "\\n";
    std::cout << "Unknown fallback: " << find_port("staging").value_or(80) << "\\n";
    return 0;
}""",
                        "expected_output": """Port: 443
Unknown fallback: 80""",
                        "explanation": "`std::optional<int>` makes failure visible in the type system with zero dynamic allocation."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens in C++ if an exception escapes out of a destructor while another exception is already unwinding?",
                        "options": [
                            "The second exception overwrites the first",
                            "std::terminate() is called immediately, aborting the program",
                            "Both exceptions are caught together",
                            "It prints a warning and continues"
                        ],
                        "correct_index": 1,
                        "explanation": "C++ destructors are implicitly `noexcept`; throwing during stack unwinding immediately invokes `std::terminate()`."
                    }
                ],
            },
        }
    ],
    2: [
        {
            "id": 2010,
            "slug": "cpp-copy-elision-nrvo",
            "name": "Copy Elision, RVO & Perfect Forwarding",
            "order": 5,
            "difficulty": "intermediate",
            "icon": "⏩",
            "subtopics": [
                "Guaranteed Copy Elision (C++17 PRValues) & NRVO",
                "Why `return std::move(local_var);` Often Hurts Performance",
                "Universal / Forwarding References (`T&&` in Template Deduction)",
                "`std::forward<T>(arg)` Inside Factory Functions (`make_unique`)",
            ],
            "learning_objectives": [
                "Let the compiler construct returned local objects directly in the caller's stack frame (RVO)",
                "Distinguish rvalue references (`Widget&&`) from template forwarding references (`T&&`)",
                "Preserve lvalue/rvalue categories cleanly across wrapper templates with `std::forward`",
            ],
            "lesson_content": {
                "introduction": (
                    "Students learning move semantics often write `return std::move(vec);` thinking it speeds up returns—yet it "
                    "actually **disables Named Return Value Optimization (NRVO)**, forcing a move where the compiler would have constructed "
                    "the vector straight in caller memory with ZERO moves and ZERO copies!\n\n"
                    "Knowing when to write plain `return vec;` versus `std::forward<T>(args)` separates fluent Modern C++ engineers from beginners."
                ),
                "explanation": """### 1. Golden Rule of Returning Locals
Write **`return result;`**, NOT `return std::move(result);`. Since C++17, prvalue copy elision is mandatory by standard, and returning a named local invokes NRVO (or automatically moves if NRVO doesn't apply)!
""",
                "examples": [
                    {
                        "title": "Perfect Forwarding Wrapper Factory",
                        "code": """#include <iostream>
#include <utility>
#include <string>

struct Job {
    std::string name;
    Job(std::string n) : name(std::move(n)) { std::cout << "Created Job: " << name << "\\n"; }
};

template<typename T, typename... Args>
T build(Args&&... args) {
    return T(std::forward<Args>(args)...);
}

int main() {
    auto j = build<Job>(std::string("IndexRebuild"));
    return 0;
}""",
                        "expected_output": """Created Job: IndexRebuild""",
                        "explanation": "`std::forward<Args>(args)...` preserves exact rvalue/lvalue category into `Job`'s constructor."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Should you normally write `return std::move(local_vec);` when returning a local `std::vector` by value?",
                        "options": [
                            "Yes, it is always faster",
                            "No, it inhibits compiler Return Value Optimization (NRVO)",
                            "Yes, otherwise it fails to compile",
                            "Only in debug builds"
                        ],
                        "correct_index": 1,
                        "explanation": "Returning `local_vec` directly enables zero-move RVO/NRVO and falls back to moving automatically if elision isn't possible."
                    }
                ],
            },
        },
        {
            "id": 2011,
            "slug": "cpp-rule-of-zero",
            "name": "The Rule of Zero, Weak Pointers & Cycles",
            "order": 6,
            "difficulty": "intermediate",
            "icon": "♻️",
            "subtopics": [
                "The Rule of Zero: Composing `unique_ptr`, `string` & `vector`",
                "Reference Cycles with `std::shared_ptr` (Memory Leak Trap)",
                "Breaking Cycles Cleanly Using `std::weak_ptr` & `.lock()`",
                "Control Block Layout in `std::make_shared<T>()`",
            ],
            "learning_objectives": [
                "Eliminate hand-written destructors and copy operators completely using the Rule of Zero",
                "Detect and break parent-child `std::shared_ptr` reference cycles using `std::weak_ptr`",
                "Explain why `std::make_shared` performs 1 heap allocation instead of 2",
            ],
            "lesson_content": {
                "introduction": (
                    "Better than the Rule of Five is the **Rule of Zero**: if your class relies solely on RAII members like "
                    "`std::string`, `std::vector`, and `std::unique_ptr`, you write **zero** custom destructors, copy constructors, or "
                    "move assignment operators—the compiler generates all of them cleanly and bug-free!\n\n"
                    "When sharing graph nodes with `std::shared_ptr`, mutual strong references create cyclic reference counts that never "
                    "reach zero. `std::weak_ptr` observes a control block without owning it, breaking cycles safely."
                ),
                "explanation": """### 1. Breaking Graph Cycles with `std::weak_ptr`
Use `std::weak_ptr<Node>` for parent back-pointers or caches. Before reading the target, call `if (auto sp = weak_parent.lock())` which atomically promotes to a temporary `shared_ptr` if still alive, or returns empty if destroyed!
""",
                "examples": [
                    {
                        "title": "Safe Observer Pattern via std::weak_ptr",
                        "code": """#include <iostream>
#include <memory>

int main() {
    std::weak_ptr<int> observer;
    {
        auto owner = std::make_shared<int>(99);
        observer = owner;
        if (auto locked = observer.lock()) {
            std::cout << "Inside scope, value = " << *locked << "\\n";
        }
    } // owner destroyed here -> refcount reaches 0!

    std::cout << "After scope expired? " << (observer.expired() ? "YES" : "NO") << "\\n";
    return 0;
}""",
                        "expected_output": """Inside scope, value = 99
After scope expired? YES""",
                        "explanation": "`observer.lock()` safely checks liveness without preventing destruction."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why is `std::make_shared<Widget>()` generally faster than `std::shared_ptr<Widget>(new Widget())`?",
                        "options": [
                            "It skips running Widget's constructor",
                            "It allocates the Widget object and reference-count control block together in one single heap allocation",
                            "It uses stack memory only",
                            "It disables thread safety"
                        ],
                        "correct_index": 1,
                        "explanation": "`std::make_shared` combines control block + object allocation into one heap block, improving cache locality and exception safety."
                    }
                ],
            },
        }
    ],
    3: [
        {
            "id": 2012,
            "slug": "cpp-inheritance-composition",
            "name": "Polymorphic Hierarchies, override, final & CRTP",
            "order": 8,
            "difficulty": "intermediate",
            "icon": "🏛️",
            "subtopics": [
                "Compile-Time Checked Dispatch with `override` and `final`",
                "Object Slicing Trap When Passing Derived Objects by Value",
                "Static Polymorphism via CRTP (Zero VTable Overhead)",
                "Value-Based Polymorphism with `std::variant` & `std::visit`",
            ],
            "learning_objectives": [
                "Always annotate overridden methods with `override` to catch signature mismatches at compile time",
                "Prevent Object Slicing by passing polymorphic bases by pointer or reference",
                "Replace heavy inheritance trees with `std::variant` + `std::visit` when closed types are known",
            ],
            "lesson_content": {
                "introduction": (
                    "Subtle bugs happen in C++ when a derived method slightly mismatches a base `virtual` signature—creating a new hidden "
                    "method instead of overriding! C++11's **`override`** keyword turns silent runtime bugs into instant compiler errors.\n\n"
                    "Meanwhile, **Object Slicing** occurs if you store derived classes by value inside `std::vector<Base>`, stripping off "
                    "every derived field and resetting the vptr!"
                ),
                "explanation": """### 1. Object Slicing vs Polymorphic Pointers
- ❌ `std::vector<Shape> shapes;` -> **Slices** `Circle` into plain `Shape`!
- ✅ `std::vector<std::unique_ptr<Shape>> shapes;` -> Preserves full dynamic polymorphism cleanly!
- ✅ `std::vector<std::variant<Circle, Rect>> shapes;` -> Contiguous value storage with zero heap allocations!
""",
                "examples": [
                    {
                        "title": "Modern Value Polymorphism with std::variant & std::visit",
                        "code": """#include <iostream>
#include <variant>
#include <vector>

struct Circle { double r; };
struct Rect { double w, h; };
using Shape = std::variant<Circle, Rect>;

int main() {
    std::vector<Shape> shapes = {Circle{2.0}, Rect{3.0, 4.0}};
    for (const auto& s : shapes) {
        std::visit([](const auto& item) {
            if constexpr (std::is_same_v<std::decay_t<decltype(item)>, Circle>)
                std::cout << "Circle r=" << item.r << "\\n";
            else
                std::cout << "Rect " << item.w << "x" << item.h << "\\n";
        }, s);
    }
    return 0;
}""",
                        "expected_output": """Circle r=2
Rect 3x4""",
                        "explanation": "`std::variant` stores heterogeneous types contiguously inside a `std::vector` with zero heap pointers or vtable overhead."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens when a `Derived` object is copied by value into a `Base` parameter (`void draw(Base b)`)?",
                        "options": [
                            "Dynamic polymorphism works normally",
                            "Object Slicing strips away Derived-only members and resets the vptr to Base",
                            "Compile-time error",
                            "Double free occurs"
                        ],
                        "correct_index": 1,
                        "explanation": "Passing or storing polymorphic objects by base value causes Object Slicing; always pass by `Base&`, `const Base&`, or smart pointer."
                    }
                ],
            },
        },
        {
            "id": 2013,
            "slug": "cpp-lambdas-functional",
            "name": "C++20 Lambdas, Captures & Functional Pipelines",
            "order": 9,
            "difficulty": "intermediate",
            "icon": "λ",
            "subtopics": [
                "Closure Classes Generated Behind the Scenes by C++ Lambdas",
                "Capture Modes: By Value `[=]`, Reference `[&]`, Explicit & Init-Captures (`[p = std::move(ptr)]`)",
                "Zero-Overhead Higher-Order Algorithms (`std::sort`, `std::transform`)",
                "C++20 Template Lambdas & Dangling Reference Traps",
            ],
            "learning_objectives": [
                "Understand that every C++ lambda compiles to a unique inline functor struct (`operator()`)",
                "Use explicit captures and move init-captures cleanly without dangling `[&]` bugs",
                "Compose fast callbacks directly into `<algorithm>` without heap `std::function` overhead",
            ],
            "lesson_content": {
                "introduction": (
                    "Unlike Python lambdas (restricted to single expressions and allocated dynamically) or Java lambdas (which heap-box "
                    "interfaces), C++ lambdas compile into anonymous zero-overhead **functor structs** that the compiler can inline "
                    "completely into tight machine loops!"
                ),
                "explanation": """### 1. Lambda Capture Safety
Avoid blind `[&]` captures on asynchronous or stored lambdas—if local variables go out of scope before the lambda runs, `[&]` reads dead stack memory! Prefer explicit `[id, &counter]` or move init-capture `[data = std::move(vec)]`.
""",
                "examples": [
                    {
                        "title": "Lambda Closure with Move Init-Capture & std::sort",
                        "code": """#include <iostream>
#include <vector>
#include <algorithm>

int main() {
    std::vector<int> nums = {5, 1, 9, 3, 7};
    int threshold = 4;

    std::sort(nums.begin(), nums.end(), [](int a, int b) { return a > b; });
    auto count = std::count_if(nums.begin(), nums.end(), [threshold](int x) { return x > threshold; });

    std::cout << "Descending top: " << nums[0] << " | >4 count: " << count << "\\n";
    return 0;
}""",
                        "expected_output": """Descending top: 9 | >4 count: 3""",
                        "explanation": "Comparator and predicate lambdas compile directly inline inside `std::sort` and `std::count_if`."
                    }
                ],
                "quizzes": [
                    {
                        "question": "How is a C++ lambda expression implemented by the compiler?",
                        "options": [
                            "As an anonymous struct with an overloaded `operator()`",
                            "Via reflection at runtime",
                            "As a heap-allocated Python dictionary",
                            "Using `malloc`"
                        ],
                        "correct_index": 0,
                        "explanation": "The C++ compiler synthesizes a unique unnamed class whose `operator()` holds the lambda body and captured fields."
                    }
                ],
            },
        }
    ],
    4: [
        {
            "id": 2014,
            "slug": "cpp-algorithms-ranges",
            "name": "STL Algorithms, Iterators & C++20 Ranges",
            "order": 11,
            "difficulty": "intermediate",
            "icon": "🔭",
            "subtopics": [
                "The 5 Iterator Categories (Input, Forward, Bidirectional, Random Access, Contiguous)",
                "Erase-Remove Idiom vs C++20 `std::erase_if`",
                "Composable Lazy Pipelines via C++20 `std::views` (`filter`, `transform`, `take`)",
                "Iterator Invalidation Rules Across Vector, Deque & Map",
            ],
            "learning_objectives": [
                "Never manually write loops when standard algorithms (`std::find_if`, `std::partition`, `std::accumulate`) convey intent",
                "Avoid iterator invalidation crashes when modifying containers during iteration",
                "Build zero-allocation lazy transformation pipelines with C++20 `std::views`",
            ],
            "lesson_content": {
                "introduction": (
                    "**Iterator invalidation** is one of the top crashes in C++: pushing into a `std::vector` inside a loop can reallocate "
                    "its backing buffer and turn every existing pointer/iterator into a dangling trap!\n\n"
                    "Meanwhile, **C++20 Ranges (`<ranges>`)** bring Python-generator-style lazy `| views::filter | views::transform` "
                    "pipelines directly into C++ with zero intermediate vector allocations."
                ),
                "explanation": """### 1. Iterator Invalidation Quick Reference
| Container | On Insertion | On Erasure |
|---|---|---|
| `std::vector` | Invalidates ALL iterators if capacity grows (`size == capacity`) | Invalidates erased + following iterators |
| `std::unordered_map` | Rehash invalidates iterators (references/pointers to elements stay valid!) | Only erased iterator invalidates |
| `std::map` / `std::list` | Zero invalidation of existing iterators! | Only erased iterator invalidates |
""",
                "examples": [
                    {
                        "title": "Modern C++20 Lazy Views Pipeline",
                        "code": """#include <iostream>
#include <vector>
#include <ranges>

int main() {
    std::vector<int> nums = {1, 2, 3, 4, 5, 6, 7, 8};
    auto pipeline = nums
        | std::views::filter([](int n) { return n % 2 == 0; })
        | std::views::transform([](int n) { return n * n; })
        | std::views::take(3);

    std::cout << "First 3 even squares: ";
    for (int v : pipeline) std::cout << v << " ";
    std::cout << "\\n";
    return 0;
}""",
                        "expected_output": """First 3 even squares: 4 16 36""",
                        "explanation": "Pipeline executes lazily element-by-element and stops after producing 3 outputs without touching `8`."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens to existing iterators into a `std::vector` when `push_back` triggers reallocation?",
                        "options": [
                            "They automatically update to the new buffer",
                            "All existing iterators, pointers, and references become invalid (dangling)",
                            "Only `end()` invalidates",
                            "Nothing changes"
                        ],
                        "correct_index": 1,
                        "explanation": "Growing capacity moves elements to a newly allocated heap buffer and frees the old buffer, invalidating all pointers/iterators."
                    }
                ],
            },
        },
        {
            "id": 2015,
            "slug": "cpp-maps-hash-performance",
            "name": "std::map, Unordered Maps & Hash Table Tuning",
            "order": 12,
            "difficulty": "intermediate",
            "icon": "🗄️",
            "subtopics": [
                "Red-Black Balanced Trees (`std::map`) vs Open/Chained Hashing (`std::unordered_map`)",
                "Why `map[key]` Silently Inserts Default Elements (`at()` vs `find()` vs `contains()`)",
                "C++17 Heterogeneous Lookup & `emplace` / `try_emplace`",
                "Cache Performance: Node-Based Chaining vs Flat Hash Tables",
            ],
            "learning_objectives": [
                "Choose between ordered $O(\\log N)$ `std::map` and average $O(1)$ `std::unordered_map` accurately",
                "Use `try_emplace` and `.contains()` (C++20) to eliminate unnecessary lookups and copies",
                "Avoid accidental default insertions caused by `operator[]`",
            ],
            "lesson_content": {
                "introduction": (
                    "`std::map` guarantees sorted traversal in $O(\\log N)$ time via Red-Black balanced binary trees, whereas "
                    "`std::unordered_map` hashes keys into buckets for $O(1)$ average lookup.\n\n"
                    "Beware: writing `if (counts[\"missing\"] == 0)` on a `std::map` silently allocates a brand-new heap node with key "
                    "`\"missing\"`! Always use `.find()`, `.at()`, or C++20 `.contains()` for read-only lookups."
                ),
                "explanation": """### 1. Efficient Map Insertion: `try_emplace` (C++17)
Instead of checking `.find()` then calling `insert()` (two hash lookups!), `map.try_emplace(key, constructor_args...)` performs **one single lookup** and only constructs the value if `key` didn't already exist!
""",
                "examples": [
                    {
                        "title": "Safe Zero-Allocation Lookup with contains() and try_emplace()",
                        "code": """#include <iostream>
#include <unordered_map>
#include <string>

int main() {
    std::unordered_map<std::string, int> latency_ms;
    latency_ms.try_emplace("auth", 12);
    latency_ms.try_emplace("auth", 999); // Ignored since "auth" exists!

    if (latency_ms.contains("auth")) {
        std::cout << "Auth SLA: " << latency_ms.at("auth") << " ms\\n";
    }
    return 0;
}""",
                        "expected_output": """Auth SLA: 12 ms""",
                        "explanation": "`try_emplace` guarantees existing entries aren't overwritten and avoids wasted value construction."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What side effect occurs when reading `my_map[\"nonexistent\"]` on a non-const `std::map<std::string, int>`?",
                        "options": [
                            "Throws `std::out_of_range`",
                            "Inserts a new entry `\"nonexistent\" -> 0` into the map",
                            "Returns `nullptr`",
                            "Does not compile"
                        ],
                        "correct_index": 1,
                        "explanation": "`operator[]` default-inserts missing keys; use `.find()`, `.at()`, or `.contains()` for read-only checks."
                    }
                ],
            },
        }
    ],
    5: [
        {
            "id": 2016,
            "slug": "cpp-mutexes-scoped-lock",
            "name": "std::jthread, scoped_lock & Condition Variables",
            "order": 14,
            "difficulty": "advanced",
            "icon": "🔐",
            "subtopics": [
                "C++20 `std::jthread` RAII Auto-Joining & Cooperative `std::stop_token`",
                "Deadlock-Free Multi-Mutex Locking via `std::scoped_lock(m1, m2)`",
                "Reader-Writer Locks (`std::shared_mutex`) for Read-Heavy Caches",
                "`std::condition_variable` with Predicate Lambdas",
            ],
            "learning_objectives": [
                "Prefer C++20 `std::jthread` over `std::thread` to eliminate accidental `std::terminate()` crashes",
                "Lock multiple mutexes simultaneously without deadlock using `std::scoped_lock`",
                "Boost read concurrency using `std::shared_mutex`",
            ],
            "lesson_content": {
                "introduction": (
                    "Forgetting `.join()` or `.detach()` before a `std::thread` goes out of scope (even during an exception!) calls "
                    "`std::terminate()` and crashes your entire application. **C++20 `std::jthread`** fixes this with built-in RAII joining "
                    "and cooperative cancellation tokens (`stop_token`).\n\n"
                    "Meanwhile, **`std::scoped_lock(mtxA, mtxB)`** (C++17) locks multiple mutexes atomically using deadlock-avoidance algorithms!"
                ),
                "explanation": """### 1. `std::lock_guard` vs `std::unique_lock` vs `std::scoped_lock`
- `std::scoped_lock lck(m1, m2);`: Lock 1 or N mutexes with zero deadlock risk.
- `std::unique_lock<std::mutex> lck(m);`: Required when pairing with `std::condition_variable` or manual unlock/relock.
""",
                "examples": [
                    {
                        "title": "Deadlock-Free Dual-Account Transfer with std::scoped_lock",
                        "code": """#include <iostream>
#include <mutex>

struct Account {
    std::mutex mtx;
    int balance;
};

void transfer(Account& from, Account& to, int amt) {
    std::scoped_lock lock(from.mtx, to.mtx); // Deadlock-free across arbitrary lock order!
    from.balance -= amt;
    to.balance += amt;
}

int main() {
    Account a{ {}, 500 }, b{ {}, 200 };
    transfer(a, b, 150);
    std::cout << "A=" << a.balance << ", B=" << b.balance << "\\n";
    return 0;
}""",
                        "expected_output": """A=350, B=350""",
                        "explanation": "`std::scoped_lock` guarantees consistent lock acquisition order even if another thread calls `transfer(b, a, 50)` concurrently."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which C++17 RAII lock acquires multiple mutexes simultaneously while preventing AB-BA deadlocks?",
                        "options": ["std::lock_guard", "std::scoped_lock", "std::atomic_flag", "std::recursive_mutex"],
                        "correct_index": 1,
                        "explanation": "`std::scoped_lock(m1, m2, ...)` acquires all mutexes safely using a deadlock-avoidance algorithm and unlocks on scope exit."
                    }
                ],
            },
        },
        {
            "id": 2017,
            "slug": "cpp-async-futures-pools",
            "name": "Futures, Promises, Thread Pools & Coroutines",
            "order": 15,
            "difficulty": "advanced",
            "icon": "⚡",
            "subtopics": [
                "Producer/Consumer Asynchronous Results via `std::promise` & `std::future`",
                "`std::async(std::launch::async, ...)` & Exception Propagation Across Threads",
                "Designing Work-Stealing / Bounded Thread Pools",
                "C++20 Stackless Coroutines (`co_await`, `co_yield`) Overview",
            ],
            "learning_objectives": [
                "Return computed values and exceptions cleanly across threads via `std::future`",
                "Always specify `std::launch::async` when eager background execution is required",
                "Understand why C++20 stackless coroutines scale to millions of concurrent connections",
            ],
            "lesson_content": {
                "introduction": (
                    "Spawning raw threads per task wastes microseconds of OS kernel overhead. Production C++ servers pass tasks into a "
                    "pre-warmed **Thread Pool** returning `std::future<T>` handles—allowing callers to continue useful work and retrieve "
                    "results (or rethrow exceptions cleanly) later via `.get()`."
                ),
                "explanation": """### 1. Exception Propagation Across Thread Boundaries
If an exception is thrown inside a `std::thread`, the app crashes immediately unless caught. With `std::async` or `std::packaged_task`, any thrown exception is automatically captured into the `std::future` and cleanly rethrown when the caller invokes `fut.get()`!
""",
                "examples": [
                    {
                        "title": "Parallel Background Task with std::async & std::future",
                        "code": """#include <iostream>
#include <future>

int compute_checksum(int seed) {
    return seed * 1024 + 42;
}

int main() {
    auto fut = std::async(std::launch::async, compute_checksum, 8);
    std::cout << "Main thread stays responsive...\\n";
    std::cout << "Async Result: " << fut.get() << "\\n";
    return 0;
}""",
                        "expected_output": """Main thread stays responsive...
Async Result: 8234""",
                        "explanation": "`std::launch::async` forces concurrent thread execution and transfers the return value cleanly through `fut.get()`."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What happens if the function inside `std::async` throws an exception?",
                        "options": [
                            "The program terminates silently",
                            "The exception is stored in the `std::future` and rethrown when `.get()` is called",
                            "It returns default 0",
                            "It retries 3 times"
                        ],
                        "correct_index": 1,
                        "explanation": "`std::future` transports either the computed value or the captured `std::exception_ptr` to `.get()`."
                    }
                ],
            },
        }
    ],
    6: [
        {
            "id": 2018,
            "slug": "cpp-variadic-templates-ifconstexpr",
            "name": "Variadic Templates, Fold Expressions & if constexpr",
            "order": 17,
            "difficulty": "advanced",
            "icon": "🧩",
            "subtopics": [
                "Type-Safe Parameter Packs (`template <typename... Args>`)",
                "C++17 Unary & Binary Fold Expressions (`(... + args)`)",
                "Eliminating Recursive Template Specialization via `if constexpr`",
                "Compile-Time Type Traits (`<type_traits>`)",
            ],
            "learning_objectives": [
                "Write variadic functions accepting arbitrary numbers and types cleanly at compile time",
                "Collapse parameter packs concisely using C++17 fold expressions",
                "Branch compile-time code cleanly without SFINAE boilerplate using `if constexpr`",
            ],
            "lesson_content": {
                "introduction": (
                    "C's `printf(...)` used unsafe `va_list` macros with zero compile-time type checking. Modern C++ replaces `va_list` "
                    "with **Variadic Templates**, **C++17 Fold Expressions**, and **`if constexpr`**—letting functions like `std::format`, "
                    "`std::make_unique`, and custom loggers inspect every argument's exact type at compile time with zero runtime overhead!"
                ),
                "explanation": """### 1. C++17 Fold Expression Magic
Summing any number of arguments at compile time or runtime takes 1 line:
```cpp
template<typename... Args>
auto sum_all(Args... args) {
    return (args + ...);
}
```
The compiler unfolds `(a + (b + (c + d)))` directly into registers!
""",
                "examples": [
                    {
                        "title": "Type-Safe Variadic Logger via Fold Expression",
                        "code": """#include <iostream>

template<typename... Args>
void log_all(Args&&... args) {
    ((std::cout << args << " "), ...);
    std::cout << "\\n";
}

template<typename... Nums>
auto sum_pack(Nums... n) { return (n + ... + 0); }

int main() {
    log_all("Status:", 200, "Latency:", 4.5, "ms");
    std::cout << "Sum: " << sum_pack(10, 20, 30, 40) << "\\n";
    return 0;
}""",
                        "expected_output": """Status: 200 Latency: 4.5 ms 
Sum: 100""",
                        "explanation": "Fold expressions expand variadic parameter packs without recursive template instantiations."
                    }
                ],
                "quizzes": [
                    {
                        "question": "In C++17, what does `(args + ...)` represent inside a variadic template?",
                        "options": [
                            "Pointer arithmetic",
                            "A fold expression combining all elements of parameter pack `args` with `+`",
                            "Lambda capture",
                            "Runtime loop"
                        ],
                        "correct_index": 1,
                        "explanation": "Fold expressions concisely apply a binary operator across every element in a template parameter pack."
                    }
                ],
            },
        },
        {
            "id": 2019,
            "slug": "cpp-cmake-modules-tooling",
            "name": "C++20 Modules, CMake & Static Analysis",
            "order": 18,
            "difficulty": "intermediate",
            "icon": "📦",
            "subtopics": [
                "Header Inclusion Scaling Limits vs C++20 Modules (`export module`, `import`)",
                "Modern Target-Based CMake (`target_link_libraries`, `CXX_STANDARD 20`)",
                "Catching Memory & Race Bugs Early with Sanitizers (`ASan`, `UBSan`, `TSan`)",
                "Package Management with `vcpkg` & `Conan`",
            ],
            "learning_objectives": [
                "Explain why `#include <vector>` parsing slowed C++ builds and how C++20 Modules eliminate duplicate parsing",
                "Structure clean target-scoped `CMakeLists.txt` build definitions",
                "Enable `-fsanitize=address,undefined` during CI testing",
            ],
            "lesson_content": {
                "introduction": (
                    "C++ inherits C's `#include` textual copy-paste model—causing a simple `#include <iostream>` to expand to tens of "
                    "thousands of lines in every `.cpp` file. **C++20 Modules** compile exported interfaces once into Binary Module Interfaces "
                    "(BMIs), cutting large codebase compile times dramatically and isolating macros cleanly.\n\n"
                    "Paired with target-based **CMake** and runtime sanitizers, modern C++ builds rival high-level ecosystems in maintainability."
                ),
                "explanation": """### 1. Target-Based CMake Best Practice
Never set global compiler flags (`include_directories`); attach properties to specific targets:
```cmake
add_executable(engine src/main.cpp)
target_compile_features(engine PRIVATE cxx_std_20)
target_compile_options(engine PRIVATE -Wall -Wextra -Wpedantic)
```
""",
                "examples": [
                    {
                        "title": "Modern C++20 CMakeLists.txt & Compile-Time Feature Check",
                        "code": """#include <iostream>

int main() {
    std::cout << "C++ Standard Macro: " << __cplusplus << "\\n";
#ifdef __has_include
    std::cout << "Has <version> header: " << __has_include(<version>) << "\\n";
#endif
    return 0;
}""",
                        "expected_output": """C++ Standard Macro: 202002
Has <version> header: 1""",
                        "explanation": "Verifies C++20 compilation standard (`202002`) and header availability portably."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which sanitizer flag catches thread data races in C++ test suites at runtime?",
                        "options": ["-fsanitize=leak", "-fsanitize=thread", "-O3", "-Wall"],
                        "correct_index": 1,
                        "explanation": "ThreadSanitizer (`-fsanitize=thread`) instruments memory accesses to detect unsynchronized concurrent reads/writes."
                    }
                ],
            },
        }
    ],
    7: [
        {
            "id": 2020,
            "slug": "cpp-profiling-branchless-perf",
            "name": "Profiling, Branch Prediction & Benchmark Traps",
            "order": 20,
            "difficulty": "advanced",
            "icon": "📊",
            "subtopics": [
                "CPU Pipeline Stalls & Branch Prediction Penalties (~15–20 Cycles)",
                "C++20 `[[likely]]` / `[[unlikely]]` Attributes & Branchless CMOV Code",
                "Microbenchmarking Pitfalls (Dead-Code Elimination & Warmup)",
                "Memory-Bound vs Compute-Bound Bottlenecks (`perf`, `valgrind --tool=cachegrind`)",
            ],
            "learning_objectives": [
                "Prevent optimizing compilers from deleting dead benchmark loops (`DoNotOptimize`)",
                "Identify unpredictable branch-heavy loops and rewrite hot paths branchlessly",
                "Measure real nanoseconds reliably with `std::chrono::steady_clock`",
            ],
            "lesson_content": {
                "introduction": (
                    "Writing a microbenchmark without understanding dead-code elimination tricks you into thinking a loop took 0.1 ns—"
                    "because GCC saw the result wasn't used and deleted the entire loop!\n\n"
                    "On modern deeply pipelined CPUs, an unpredictable `if` branch (`50%` random data) flushes the instruction pipeline and "
                    "costs ~15–20 clock cycles per misprediction—often slower than doing extra arithmetic without branching."
                ),
                "explanation": """### 1. Timing Rule #1: Use `steady_clock`, Never `system_clock`
`system_clock` can jump backwards during NTP time syncs! Always benchmark durations with monotonic `std::chrono::steady_clock` (or `high_resolution_clock`).
""",
                "examples": [
                    {
                        "title": "Accurate Monotonic Timing with std::chrono",
                        "code": """#include <iostream>
#include <chrono>

int main() {
    auto t0 = std::chrono::steady_clock::now();
    volatile long long sum = 0;
    for (int i = 0; i < 100000; i++) sum += i;
    auto t1 = std::chrono::steady_clock::now();
    auto us = std::chrono::duration_cast<std::chrono::microseconds>(t1 - t0).count();
    std::cout << "Sum=" << sum << " computed in " << us << " us\\n";
    return 0;
}""",
                        "expected_output": """Sum=4999950000 computed in 85 us""",
                        "explanation": "Uses monotonic `steady_clock` and `volatile` sink to prevent dead-code elimination during benchmarking."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why should latency benchmarks use `std::chrono::steady_clock` instead of `system_clock`?",
                        "options": [
                            "It measures in lightyears",
                            "steady_clock is monotonic and immune to wall-clock NTP adjustments",
                            "system_clock only works on Windows",
                            "steady_clock bypasses the CPU"
                        ],
                        "correct_index": 1,
                        "explanation": "`steady_clock` guarantees time only moves forward at a constant tick rate."
                    }
                ],
            },
        },
        {
            "id": 2021,
            "slug": "cpp-systems-design-capstone",
            "name": "Low-Latency Order Book & Lock-Free Ring Buffers",
            "order": 21,
            "difficulty": "advanced",
            "icon": "💎",
            "subtopics": [
                "Single-Producer Single-Consumer (SPSC) Lock-Free Ring Buffer Architecture",
                "Cache-Line Padding (`alignas(64)`) to Eliminate False Sharing",
                "Fixed-Capacity Pools & Zero-Allocation Hot Paths",
                "Deterministic Tail Latency (p99.9) Engineering",
            ],
            "learning_objectives": [
                "Design an SPSC ring buffer using `std::atomic` acquire/release indices",
                "Align producer and consumer indices onto separate 64-byte cache lines (`alignas(64)`)",
                "Eliminate `new`/`malloc` from real-time audio, trading, and robotics hot paths",
            ],
            "lesson_content": {
                "introduction": (
                    "In high-frequency trading engines, audio DSP plugins, and game physics loops, a single `malloc()` call or mutex "
                    "contention spike destroys p99.9 latency.\n\n"
                    "The gold-standard architecture is a **fixed-size SPSC Lock-Free Ring Buffer** padded with C++11 `alignas(64)` so "
                    "the producer core and consumer core never bounce cache lines across CPU cores (False Sharing)."
                ),
                "explanation": """### 1. Eliminating False Sharing with `alignas(64)`
If `atomic<size_t> head` and `atomic<size_t> tail` sit next to each other (8 bytes apart), they share the same 64-byte CPU cache line! Every time the producer updates `head`, the consumer's cached `tail` gets invalidated across cores. Adding `alignas(64)` gives each variable its own private cache line!
""",
                "examples": [
                    {
                        "title": "Cache-Aligned Lock-Free SPSC Queue Skeleton",
                        "code": """#include <iostream>
#include <array>
#include <atomic>

template<typename T, size_t Cap>
class SpscRingBuffer {
    std::array<T, Cap> buf_{};
    alignas(64) std::atomic<size_t> head_{0};
    alignas(64) std::atomic<size_t> tail_{0};
public:
    bool push(const T& item) {
        size_t h = head_.load(std::memory_order_relaxed);
        size_t next = (h + 1) % Cap;
        if (next == tail_.load(std::memory_order_acquire)) return false;
        buf_[h] = item;
        head_.store(next, std::memory_order_release);
        return true;
    }
    bool pop(T& out) {
        size_t t = tail_.load(std::memory_order_relaxed);
        if (t == head_.load(std::memory_order_acquire)) return false;
        out = buf_[t];
        tail_.store((t + 1) % Cap, std::memory_order_release);
        return true;
    }
};

int main() {
    SpscRingBuffer<int, 8> q;
    q.push(101); q.push(202);
    int v = 0;
    while (q.pop(v)) std::cout << "Popped: " << v << "\\n";
    return 0;
}""",
                        "expected_output": """Popped: 101
Popped: 202""",
                        "explanation": "Zero heap allocations, zero mutexes, and `alignas(64)` eliminates cross-core cache-line bouncing."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why does an SPSC lock-free ring buffer apply `alignas(64)` between `head_` and `tail_` atomics?",
                        "options": [
                            "To allocate 64 GB of memory",
                            "To prevent False Sharing by placing each atomic on its own 64-byte CPU cache line",
                            "To sort array elements",
                            "To force big-endian storage"
                        ],
                        "correct_index": 1,
                        "explanation": "Keeping producer-written `head_` and consumer-written `tail_` on separate 64-byte cache lines prevents costly MESI cache invalidations."
                    }
                ],
            },
        }
    ],
}
