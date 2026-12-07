# -*- coding: utf-8 -*-
"""
Enterprise Java 21 Curriculum Expansion (14 Additional Topics -> 21 Total Java Topics across 7 Modules)
IDs 3008..3021 preserve existing 3001..3007 without conflict.
"""

JAVA_EXTRA_TOPICS_BY_MODULE = {
    1: [
        {
            "id": 3008,
            "slug": "java-primitives-strings-pool",
            "name": "Primitives, Wrapper Boxing & String Interning Pool",
            "order": 2,
            "difficulty": "beginner",
            "icon": "🧵",
            "subtopics": [
                "Stack Primitives (`int`, `long`, `double`) vs Heap Objects (`Integer`)",
                "Autoboxing Overhead & The `-128..127` Integer Cache Trap (`==` vs `.equals()`)",
                "`String` Immutability, String Constant Pool & Compact Strings (Java 9+)",
                "Why `StringBuilder` Beats `+` Concatenation Inside Loops ($O(N)$ vs $O(N^2)$)",
            ],
            "learning_objectives": [
                "Avoid `NullPointerException` and `==` reference traps when comparing boxed `Integer` objects",
                "Use `StringBuilder` inside loops to eliminate quadratic heap allocations",
                "Explain Java 9+ Compact Strings (LATIN1 1-byte vs UTF-16 2-byte internal arrays)",
            ],
            "lesson_content": {
                "introduction": (
                    "Understanding Java's dual type system—8 value-typed **primitives** vs **heap reference objects**—is essential for "
                    "avoiding subtle production bugs. For instance, `Integer a = 127; Integer b = 127; a == b` evaluates to **`true`**, "
                    "whereas `Integer a = 128; Integer b = 128; a == b` evaluates to **`false`** due to JVM's `IntegerCache`!\n\n"
                    "Similarly, because Java `String` objects are immutable, concatenating strings inside a loop with `+=` allocates "
                    "$O(N^2)$ garbage objects until `StringBuilder` is used."
                ),
                "explanation": """### 1. Always Use `.equals()` for Reference Objects
`==` compares **memory addresses** on references, never logical value! Only primitives (`int`, `boolean`, `double`) and enums can safely use `==`.

### 2. String vs StringBuilder vs StringBuffer
- **`String`**: Immutable, thread-safe, pooled.
- **`StringBuilder`**: Mutable char/byte buffer, **not synchronized** (fastest for single-threaded loop assembly).
- **`StringBuffer`**: Legacy synchronized version of `StringBuilder` (rarely needed today).
""",
                "examples": [
                    {
                        "title": "Integer Cache Trap & Fast StringBuilder Loop",
                        "code": """public class StringAndBoxingDemo {
    public static void main(String[] args) {
        Integer x = 200, y = 200;
        System.out.println("x == y (reference): " + (x == y));
        System.out.println("x.equals(y) (value): " + x.equals(y));

        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= 5; i++) sb.append("Item-").append(i).append(" ");
        System.out.println(sb.toString().trim());
    }
}""",
                        "expected_output": """x == y (reference): false
x.equals(y) (value): true
Item-1 Item-2 Item-3 Item-4 Item-5""",
                        "explanation": "Demonstrates why `.equals()` is mandatory above 127 and how `StringBuilder` avoids temporary `String` churn."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why does `Integer a = 200; Integer b = 200; System.out.println(a == b);` print `false` in Java?",
                        "options": [
                            "200 overflows Integer",
                            "`==` compares object references, and JVM only caches boxed Integers from -128 to 127 by default",
                            "Java compares integers randomly",
                            "Integer is mutable"
                        ],
                        "correct_index": 1,
                        "explanation": "Values outside `[-128, 127]` allocate distinct `Integer` heap objects, so `==` compares distinct addresses; always use `.equals()`."
                    }
                ],
            },
        },
        {
            "id": 3009,
            "slug": "java-bytecode-jit-compilation",
            "name": "ClassLoaders, Bytecode Execution & JIT C2 Tiering",
            "order": 3,
            "difficulty": "intermediate",
            "icon": "⚙️",
            "subtopics": [
                "From `.java` -> `.class` JVM Bytecode Stack Machine",
                "ClassLoader Delegation Hierarchy (Bootstrap, Platform, Application)",
                "HotSpot Tiered Compilation: Interpreter -> C1 -> C2 Native Machine Code",
                "Method Inlining, Escape Analysis & Stack Allocation in HotSpot",
            ],
            "learning_objectives": [
                "Inspect JVM bytecode instructions using `javap -c` conceptually",
                "Explain why JVM applications warm up over the first few thousand requests (JIT compilation)",
                "Understand how Escape Analysis eliminates short-lived heap allocations automatically",
            ],
            "lesson_content": {
                "introduction": (
                    "Java isn't 'interpreted and slow'—after warming up hot methods, HotSpot's **C2 JIT Compiler** profiles runtime branch "
                    "probabilities, devirtualizes interfaces, inlines small methods, and emits native CPU machine code rivaling C++!\n\n"
                    "**Escape Analysis** even detects when a `new` object never escapes a method and optimizes it onto registers or the stack, "
                    "generating zero garbage collection pressure."
                ),
                "explanation": """### 1. ClassLoader Parent-Delegation Security Model
When loading `java.lang.String`, the Application ClassLoader delegates upward to Platform -> Bootstrap ClassLoader first. That prevents malicious dependencies from spoofing core JDK security classes.
""",
                "examples": [
                    {
                        "title": "Observing JVM Runtime & Processor Architecture",
                        "code": """public class JvmRuntimeInfo {
    public static void main(String[] args) {
        Runtime rt = Runtime.getRuntime();
        System.out.println("Available CPU Cores: " + rt.availableProcessors());
        System.out.println("Max Heap (MB): " + (rt.maxMemory() / (1024 * 1024)));
        System.out.println("Java Version: " + System.getProperty("java.version"));
    }
}""",
                        "expected_output": """Available CPU Cores: 4
Max Heap (MB): 512
Java Version: 21""",
                        "explanation": "Queries JVM runtime heap ergonomics and CPU core count exposed to HotSpot."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What does HotSpot's Escape Analysis optimization do when a newly created object never escapes its local method?",
                        "options": [
                            "Throws OutOfMemoryError",
                            "Can scalar-replace fields into CPU registers / stack, skipping heap allocation entirely",
                            "Serializes it to disk",
                            "Marks it `volatile`"
                        ],
                        "correct_index": 1,
                        "explanation": "Escape Analysis allows HotSpot JIT to eliminate heap allocations and lock synchronization for thread-local temporary objects."
                    }
                ],
            },
        }
    ],
    2: [
        {
            "id": 3010,
            "slug": "java-generics-type-erasure",
            "name": "Generics, Wildcards (PECS) & Type Erasure",
            "order": 5,
            "difficulty": "intermediate",
            "icon": "🧩",
            "subtopics": [
                "Compile-Time Type Safety Without Runtime Casting Bugs",
                "Bounded Type Parameters (`<T extends Comparable<T>>`)",
                "Producer `extends`, Consumer `super` (PECS) Variance Rule",
                "Type Erasure Mechanics & Why `new T()` / `instanceof List<String>` Fails",
            ],
            "learning_objectives": [
                "Apply Joshua Bloch's PECS rule (`? extends T` vs `? super T`) to flexible collection APIs",
                "Explain Java Type Erasure and why generics don't preserve `T` at runtime",
                "Write clean generic utility classes and bounded service interfaces",
            ],
            "lesson_content": {
                "introduction": (
                    "Java 5 Generics catch type mismatches at compile time (`List<String>` rejects integers immediately). However, to keep "
                    "backward compatibility with older JVM bytecode, Java uses **Type Erasure**: replacing `T` with `Object` (or its upper "
                    "bound) after compilation.\n\n"
                    "Meanwhile, Java generics are **invariant** (`List<Integer>` is NOT a subtype of `List<Number>`), solved cleanly using "
                    "bounded wildcards via **PECS: Producer `extends`, Consumer `super`**."
                ),
                "explanation": """### 1. Mastering PECS (`? extends` vs `? super`)
- **If a collection PRODUCES `T` items for you to read**: use `List<? extends T>`.
- **If you CONSUME / add `T` items into the collection**: use `List<? super T>`.
- **If you both read AND write**: use exact `List<T>`.
""",
                "examples": [
                    {
                        "title": "Generic Bounded Max Finder & PECS Sum Helper",
                        "code": """import java.util.List;

public class GenericsPecsDemo {
    public static double sumNumbers(List<? extends Number> nums) {
        double total = 0.0;
        for (Number n : nums) total += n.doubleValue();
        return total;
    }

    public static void main(String[] args) {
        List<Integer> ints = List.of(10, 20, 30);
        List<Double> dbls = List.of(1.5, 2.5);
        System.out.println("Int sum: " + sumNumbers(ints));
        System.out.println("Double sum: " + sumNumbers(dbls));
    }
}""",
                        "expected_output": """Int sum: 60.0
Double sum: 4.0""",
                        "explanation": "`List<? extends Number>` cleanly accepts both `List<Integer>` and `List<Double>` since it only reads values."
                    }
                ],
                "quizzes": [
                    {
                        "question": "According to the PECS principle, which wildcard accepts a list from which you ONLY READ `Number` elements?",
                        "options": ["List<Number>", "List<? extends Number>", "List<? super Number>", "List<?>"],
                        "correct_index": 1,
                        "explanation": "Producer Extends: a collection producing `Number` instances for reading uses `? extends Number`."
                    }
                ],
            },
        },
        {
            "id": 3011,
            "slug": "java-exceptions-optional-records",
            "name": "Exceptions, Try-with-Resources & Java 21 Pattern Matching",
            "order": 6,
            "difficulty": "intermediate",
            "icon": "🎯",
            "subtopics": [
                "Checked vs Unchecked Exceptions & Domain Error Design",
                "Automatic Resource Cleanup via `try (var res = ...)` (`AutoCloseable`)",
                "Null-Safe Functional Pipelines with `Optional<T>`",
                "Java 21 Pattern Matching for `switch` & Record Deconstruction",
            ],
            "learning_objectives": [
                "Always close streams, DB connections, and locks using `try-with-resources`",
                "Use `Optional<T>` only as return types (never fields or parameters)",
                "Eliminate verbose casts with Java 21 exhaustive `switch` pattern matching",
            ],
            "lesson_content": {
                "introduction": (
                    "Modern Java (17–21 LTS) dramatically reduced legacy verbosity! **`try-with-resources`** eliminates nested `finally { close(); }` "
                    "resource leaks, while **Java 21 Sealed Interfaces + Switch Pattern Matching** give Java algebraic data types with "
                    "compiler-checked exhaustiveness—making `NullPointerException` and missing branch bugs far rarer."
                ),
                "explanation": """### 1. `try-with-resources` Always Wins
When a resource implements `AutoCloseable`, `try (var conn = ds.getConnection()) { ... }` guarantees `.close()` executes automatically in reverse declaration order, preserving primary exceptions rather than swallowing them!
""",
                "examples": [
                    {
                        "title": "Java 21 Pattern Matching Switch on Sealed Domain Events",
                        "code": """public class PatternMatchingDemo {
    sealed interface Payment permits Card, Upi {}
    record Card(String last4, double amt) implements Payment {}
    record Upi(String handle, double amt) implements Payment {}

    static String describe(Payment p) {
        return switch (p) {
            case Card c -> "Card ****" + c.last4() + " paid $" + c.amt();
            case Upi u  -> "UPI (" + u.handle() + ") paid $" + u.amt();
        };
    }

    public static void main(String[] args) {
        System.out.println(describe(new Card("4242", 99.0)));
        System.out.println(describe(new Upi("student@upi", 49.5)));
    }
}""",
                        "expected_output": """Card ****4242 paid $99.0
UPI (student@upi) paid $49.5""",
                        "explanation": "Compiler verifies exhaustiveness across `sealed interface Payment` with zero manual casting."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which interface must a custom resource implement to be usable inside Java's `try-with-resources` statement?",
                        "options": ["Serializable", "Comparable", "AutoCloseable", "Cloneable"],
                        "correct_index": 2,
                        "explanation": "Any class implementing `java.lang.AutoCloseable` (or its subinterface `Closeable`) closes automatically in a `try (...)` block."
                    }
                ],
            },
        }
    ],
    3: [
        {
            "id": 3012,
            "slug": "java-equals-hashcode-contract",
            "name": "equals/hashCode Contract, Sets & Comparable",
            "order": 8,
            "difficulty": "intermediate",
            "icon": "🔑",
            "subtopics": [
                "The Golden `equals()` and `hashCode()` Contract in Hash Collections",
                "Why Mutable Map Keys Corrupt `HashMap` / `HashSet` Lookups",
                "Natural Ordering (`Comparable<T>`) vs Custom Strategies (`Comparator.comparing`)",
                "Immutable Collections (`List.of`, `Map.of`) & Defensive Copies",
            ],
            "learning_objectives": [
                "Never override `equals()` without overriding `hashCode()` consistently",
                "Avoid mutable fields inside `HashMap` keys to prevent lost entries",
                "Sort domain collections cleanly using `Comparator.comparing(...).thenComparing(...)`",
            ],
            "lesson_content": {
                "introduction": (
                    "Overriding `equals()` without `hashCode()` is one of the most famous Java interview traps: two logically equal objects "
                    "land in **different `HashMap` buckets**, causing `map.get(key)` to return `null` even though an equal key is sitting right inside!\n\n"
                    "Java 16+ **`record`** types automatically generate rock-solid immutable `equals()`, `hashCode()`, and `toString()` methods for you."
                ),
                "explanation": """### 1. The Contract Between `equals` and `hashCode`
1. If `a.equals(b)` is `true`, then `a.hashCode() == b.hashCode()` **MUST** be `true`.
2. Reverse is NOT required (`hashCode` collisions are legal, resolved via bucket scan/`equals()`).
""",
                "examples": [
                    {
                        "title": "Clean Multi-Key Sorting with Comparator & Records",
                        "code": """import java.util.*;

public class SortingDemo {
    record Course(String name, int modules, double rating) {}

    public static void main(String[] args) {
        var courses = new ArrayList<>(List.of(
            new Course("Java 21", 7, 4.9),
            new Course("ANSI C", 7, 4.8),
            new Course("Python", 7, 4.95)
        ));
        courses.sort(Comparator.comparingDouble(Course::rating).reversed());
        courses.forEach(c -> System.out.println(c.name() + " -> ★" + c.rating()));
    }
}""",
                        "expected_output": """Python -> ★4.95
Java 21 -> ★4.9
ANSI C -> ★4.8""",
                        "explanation": "Uses immutable `record` with automatic `equals/hashCode` and clean method-reference comparator."
                    }
                ],
                "quizzes": [
                    {
                        "question": "If two objects return `true` for `a.equals(b)`, what MUST be true about their `hashCode()` values?",
                        "options": [
                            "They can be anything",
                            "They must be identical (`a.hashCode() == b.hashCode()`)",
                            "They must be negative",
                            "They must differ"
                        ],
                        "correct_index": 1,
                        "explanation": "`HashMap` and `HashSet` locate the target bucket using `hashCode()` first; unequal hashCodes break lookup guarantees."
                    }
                ],
            },
        },
        {
            "id": 3013,
            "slug": "java-streams-collectors-parallel",
            "name": "Advanced Collectors, groupingBy & Parallel Stream Traps",
            "order": 9,
            "difficulty": "intermediate",
            "icon": "🌊",
            "subtopics": [
                "Lazy Terminal vs Intermediate Stream Operations",
                "SQL-Style Analytics in Memory: `Collectors.groupingBy`, `partitioningBy`, `summarizingInt`",
                "Handling Nulls Safely & Avoiding `IllegalStateException` in `toMap()`",
                "Why `parallelStream()` Hurts Latency Inside Web Requests (ForkJoinPool Starvation)",
            ],
            "learning_objectives": [
                "Build SQL-style aggregations cleanly using `Collectors.groupingBy` and downstream collectors",
                "Solve duplicate-key collisions in `Collectors.toMap(k, v, mergeFn)`",
                "Know when `parallelStream()` speeds up CPU arrays vs starves shared `ForkJoinPool.commonPool()`",
            ],
            "lesson_content": {
                "introduction": (
                    "Java Streams don't store data—they construct lazy transformation pipelines evaluated only when a terminal operation "
                    "(`.collect()`, `.count()`, `.reduce()`) runs.\n\n"
                    "While `parallelStream()` looks like a free speed boost, calling blocking database or HTTP code inside it starves the "
                    "JVM's shared `ForkJoinPool.commonPool()`, slowing down every request across your entire server!"
                ),
                "explanation": """### 1. Three Rules of Healthy Java Streams
1. Never mutate external lists inside `.map()` / `.filter()` (keep lambdas stateless and side-effect free).
2. Always provide a merge function `(a, b) -> a` in `Collectors.toMap()` if duplicate keys are possible.
3. Reserve `parallelStream()` purely for CPU-bound in-memory math on large arrays/splits (`> 10,000` elements), NEVER for I/O!
""",
                "examples": [
                    {
                        "title": "Grouping & Aggregating Student Scores via Collectors",
                        "code": """import java.util.*;
import java.util.stream.Collectors;

public class CollectorsDemo {
    record Score(String track, int points) {}

    public static void main(String[] args) {
        var scores = List.of(
            new Score("Java", 90), new Score("Java", 95),
            new Score("Python", 88), new Score("C", 92)
        );
        Map<String, Double> avgByTrack = scores.stream().collect(
            Collectors.groupingBy(Score::track, Collectors.averagingInt(Score::points))
        );
        System.out.println("Average by Track: " + avgByTrack);
    }
}""",
                        "expected_output": """Average by Track: {Java=92.5, C=92.0, Python=88.0}""",
                        "explanation": "Downstream `Collectors.averagingInt` aggregates grouped items cleanly in one streaming pass."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why should you avoid making network or blocking database calls inside `list.parallelStream()`?",
                        "options": [
                            "Network sockets don't compile in streams",
                            "It blocks threads in the JVM-wide shared `ForkJoinPool.commonPool()`, starving unrelated tasks",
                            "It deletes list items",
                            "Streams run single-threaded"
                        ],
                        "correct_index": 1,
                        "explanation": "`parallelStream()` shares `ForkJoinPool.commonPool()` (sized to CPU cores); blocking I/O there causes global thread starvation."
                    }
                ],
            },
        }
    ],
    4: [
        {
            "id": 3014,
            "slug": "java-completablefuture-async",
            "name": "CompletableFuture, Async Pipelines & Structured Concurrency",
            "order": 11,
            "difficulty": "advanced",
            "icon": "🔀",
            "subtopics": [
                "Chaining Non-Blocking Callbacks (`thenApply`, `thenCompose`, `thenCombine`)",
                "Handling Async Failures Gracefully with `.exceptionally()` & `.handle()`",
                "Joining Fan-Out Microservice Calls via `CompletableFuture.allOf()`",
                "Java 21 Structured Concurrency Preview (`StructuredTaskScope`)",
            ],
            "learning_objectives": [
                "Fan out parallel API calls and combine results without blocking threads prematurely",
                "Pass custom Executors (or Virtual Thread executors) rather than overloading the common pool",
                "Recover gracefully from partial downstream timeouts with `.exceptionally()`",
            ],
            "lesson_content": {
                "introduction": (
                    "Enterprise API gateways routinely query Auth, Profile, Recommendations, and Inventory microservices simultaneously. "
                    "Running them sequentially sums latencies ($100 + 100 + 100 = 300\\text{ ms}$); composing them asynchronously via "
                    "**`CompletableFuture.allOf`** (or Java 21 **Virtual Threads**) cuts total latency down to the slowest single call ($100\\text{ ms}$)."
                ),
                "explanation": """### 1. `thenApply` vs `thenCompose`
- `thenApply(fn)`: Synchronous transformation ($T \\to U$), like Stream's `.map()`.
- `thenCompose(fn)`: Flattens nested async steps ($T \\to \\text{CompletableFuture}<U>$), like Stream's `.flatMap()`!
""",
                "examples": [
                    {
                        "title": "Combining Concurrent Futures Cleanly",
                        "code": """import java.util.concurrent.CompletableFuture;

public class AsyncPipelineDemo {
    public static void main(String[] args) {
        var userFuture = CompletableFuture.supplyAsync(() -> "Honey_qis");
        var xpFuture = CompletableFuture.supplyAsync(() -> 1250);

        String profile = userFuture.thenCombine(xpFuture,
            (user, xp) -> "Student: " + user + " | XP: " + xp
        ).exceptionally(err -> "Fallback Profile").join();

        System.out.println(profile);
    }
}""",
                        "expected_output": """Student: Honey_qis | XP: 1250""",
                        "explanation": "`thenCombine` runs both async suppliers concurrently and merges outputs without manual locking."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which `CompletableFuture` method flattens an asynchronous callback that itself returns another `CompletableFuture`?",
                        "options": ["thenApply", "thenCompose", "thenAccept", "join"],
                        "correct_index": 1,
                        "explanation": "`thenCompose` works like `flatMap` for asynchronous futures, preventing `CompletableFuture<CompletableFuture<T>>`."
                    }
                ],
            },
        },
        {
            "id": 3015,
            "slug": "java-jmm-locks-concurrent-maps",
            "name": "Java Memory Model, Locks & ConcurrentHashMap",
            "order": 12,
            "difficulty": "advanced",
            "icon": "⚛️",
            "subtopics": [
                "Java Memory Model (JMM): Happens-Before Guarantees & `volatile` Visibility",
                "`synchronized` Monitors vs `ReentrantLock` (`tryLock` & Fairness)",
                "`AtomicInteger` CAS Operations vs `LongAdder` Under High Contention",
                "Why `ConcurrentHashMap` Uses CAS + Per-Bin Locking Instead of Global Locks",
            ],
            "learning_objectives": [
                "Prevent stale CPU cache reads using `volatile`, `synchronized`, or `Atomic*`",
                "Explain why `ConcurrentHashMap` scales to dozens of cores without locking reads",
                "Use `computeIfAbsent` atomically without check-then-act race conditions",
            ],
            "lesson_content": {
                "introduction": (
                    "Without proper synchronization in Java, Thread A setting `running = false` may stay cached in CPU core 1's store "
                    "buffer—leaving Thread B spinning in an infinite loop forever!\n\n"
                    "The **Java Memory Model (JMM)** defines exact **Happens-Before** rules via `volatile`, `synchronized`, and "
                    "`java.util.concurrent` primitives so memory updates are both visible and race-free."
                ),
                "explanation": """### 1. Check-Then-Act Race Trap on ConcurrentHashMap
Even on `ConcurrentHashMap`, writing `if (!map.containsKey(k)) map.put(k, v);` is NOT atomic across two separate calls! Always use single atomic methods: `map.computeIfAbsent(k, key -> createValue(key))`.
""",
                "examples": [
                    {
                        "title": "Thread-Safe Atomic Aggregation with ConcurrentHashMap.merge",
                        "code": """import java.util.concurrent.ConcurrentHashMap;

public class ConcurrentMapDemo {
    public static void main(String[] args) {
        var hits = new ConcurrentHashMap<String, Integer>();
        hits.merge("/api/login", 1, Integer::sum);
        hits.merge("/api/login", 1, Integer::sum);
        hits.merge("/api/health", 1, Integer::sum);
        System.out.println("Concurrent Hits: " + hits);
    }
}""",
                        "expected_output": """Concurrent Hits: {/api/health=1, /api/login=2}""",
                        "explanation": "`merge()` updates bucket counters atomically without manual `synchronized` blocks."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Which `ConcurrentHashMap` method atomically computes and inserts a value ONLY if the key is absent?",
                        "options": ["getOrDefault", "containsKey + put", "computeIfAbsent", "replaceAll"],
                        "correct_index": 2,
                        "explanation": "`computeIfAbsent` executes atomically at the bin level, preventing two threads from computing duplicate entries."
                    }
                ],
            },
        }
    ],
    5: [
        {
            "id": 3016,
            "slug": "java-jdbc-transactions-pooling",
            "name": "JDBC Internals, SQL Injection Prevention & Connection Pools",
            "order": 14,
            "difficulty": "intermediate",
            "icon": "🗄️",
            "subtopics": [
                "Parameterized `PreparedStatement` vs String-Concatenated SQL Injection",
                "ACID Transactions, `setAutoCommit(false)`, Rollback & Isolation Levels",
                "Connection Pooling with HikariCP: Why Opening Raw Connections Per Request Fails",
                "Handling Deadlocks, Timeouts & Batch Inserts (`executeBatch()`)",
            ],
            "learning_objectives": [
                "Eliminate SQL Injection permanently with bound `PreparedStatement` placeholders",
                "Manage atomic multi-statement transactions cleanly using commit/rollback blocks",
                "Size connection pools (HikariCP) accurately for Postgres backends",
            ],
            "lesson_content": {
                "introduction": (
                    "Opening a brand-new TCP + TLS PostgreSQL connection takes ~30–100 ms—destroying API throughput under load. "
                    "**HikariCP** maintains a warm pool of pre-authenticated connections that Spring Boot checks out in microseconds.\n\n"
                    "Meanwhile, string-concatenated SQL (`\"SELECT * FROM users WHERE name='\" + input + \"'\"`) exposes your entire database "
                    "to SQL Injection; **`PreparedStatement`** binds parameters safely at the protocol level."
                ),
                "explanation": """### 1. Connection Pool Sizing Myth
A tiny pool of **10–20 connections** per microservice instance frequently outperforms a pool of 200 connections—because PostgreSQL spends CPU context-switching rather than executing queries if hundreds of connections contend simultaneously!
""",
                "examples": [
                    {
                        "title": "Safe Transactional Boundary Pattern in Java",
                        "code": """public class TransactionPattern {
    public static void executeTransfer(boolean simulateError) {
        System.out.println("[TX] BEGIN (autoCommit=false)");
        try {
            System.out.println("[SQL] PreparedStatement: UPDATE accounts SET bal = bal - ? WHERE id = ?");
            if (simulateError) throw new IllegalStateException("Insufficient balance!");
            System.out.println("[TX] COMMIT succeeded");
        } catch (Exception ex) {
            System.out.println("[TX] ROLLBACK triggered: " + ex.getMessage());
        }
    }

    public static void main(String[] args) {
        executeTransfer(false);
        executeTransfer(true);
    }
}""",
                        "expected_output": """[TX] BEGIN (autoCommit=false)
[SQL] PreparedStatement: UPDATE accounts SET bal = bal - ? WHERE id = ?
[TX] COMMIT succeeded
[TX] BEGIN (autoCommit=false)
[SQL] PreparedStatement: UPDATE accounts SET bal = bal - ? WHERE id = ?
[TX] ROLLBACK triggered: Insufficient balance!""",
                        "explanation": "Illustrates atomic commit-or-rollback boundaries guarding financial updates."
                    }
                ],
                "quizzes": [
                    {
                        "question": "How does `PreparedStatement` prevent SQL Injection attacks in JDBC?",
                        "options": [
                            "By encrypting the database password",
                            "By compiling SQL structure separately from user-supplied bound parameter values",
                            "By stripping vowels from input",
                            "By disabling SELECT queries"
                        ],
                        "correct_index": 1,
                        "explanation": "Database drivers send the SQL template and bound parameters separately, so user input can never alter SQL syntax."
                    }
                ],
            },
        },
        {
            "id": 3017,
            "slug": "java-http-client-serialization",
            "name": "Java HTTP Client, Jackson JSON & Serialization Security",
            "order": 15,
            "difficulty": "intermediate",
            "icon": "🌐",
            "subtopics": [
                "Modern `java.net.http.HttpClient` (HTTP/2 & Async Support)",
                "Jackson `ObjectMapper` Thread Safety, Records & Annotations",
                "Timeout Budgets (Connect Timeout + Request Timeout)",
                "Why Java's Legacy `ObjectInputStream` Serialization Is Deprecated/Insecure",
            ],
            "learning_objectives": [
                "Configure explicit connect & read timeouts on every outgoing HTTP integration",
                "Reuse a single Jackson `ObjectMapper` safely across threads (never instantiate per request!)",
                "Avoid legacy Java binary deserialization vulnerabilities in favor of JSON/Protobuf",
            ],
            "lesson_content": {
                "introduction": (
                    "Since Java 11, the JDK ships a built-in, modern, HTTP/2-capable **`java.net.http.HttpClient`** with both synchronous "
                    "and `CompletableFuture` async APIs—no external Apache HttpClient needed.\n\n"
                    "Rule #1 for resilient microservices: **NEVER issue an HTTP call without explicit timeouts**—a hanging downstream API "
                    "will exhaust your entire thread pool and cascade failure across your platform!"
                ),
                "explanation": """### 1. Jackson `ObjectMapper` Best Practice
Creating `new ObjectMapper()` inside an HTTP endpoint wastes 5–10 ms scanning classes and allocating caches per call. Configure ONE immutable singleton `ObjectMapper` at startup and share it across all threads!
""",
                "examples": [
                    {
                        "title": "Resilient HttpRequest Builder with Timeout Budget",
                        "code": """import java.net.URI;
import java.net.http.HttpRequest;
import java.time.Duration;

public class HttpConfigDemo {
    public static void main(String[] args) {
        HttpRequest req = HttpRequest.newBuilder()
            .uri(URI.create("https://api.example.com/v1/health"))
            .timeout(Duration.ofSeconds(5))
            .header("Accept", "application/json")
            .GET()
            .build();
        System.out.println("Configured URI: " + req.uri() + " | Timeout: " + req.timeout().get());
    }
}""",
                        "expected_output": """Configured URI: https://api.example.com/v1/health | Timeout: PT5S""",
                        "explanation": "Demonstrates immutable `HttpRequest` construction with strict 5-second request timeout."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why should a Jackson `ObjectMapper` instance be reused as a shared singleton instead of instantiated inside every API request?",
                        "options": [
                            "ObjectMapper is single-use only",
                            "Initializing ObjectMapper and reflection metadata per request is expensive, whereas configured ObjectMappers are thread-safe",
                            "It only works on Java 8",
                            "Otherwise JSON strings exceed 64 KB"
                        ],
                        "correct_index": 1,
                        "explanation": "`ObjectMapper` is thread-safe after configuration and caches serializers internally for high throughput."
                    }
                ],
            },
        }
    ],
    6: [
        {
            "id": 3018,
            "slug": "java-spring-security-jwt",
            "name": "Spring Security Filter Chain, Stateless JWT & RBAC",
            "order": 17,
            "difficulty": "advanced",
            "icon": "🛡️",
            "subtopics": [
                "DelegatingFilterProxy & The `SecurityFilterChain` Architecture",
                "Stateless Bearer JWT Authentication vs Server Session Cookies",
                "BCrypt Password Hashing & Timing-Safe Verification",
                "Method-Level Authorization (`@PreAuthorize(\"hasRole('ADMIN')\")`)",
            ],
            "learning_objectives": [
                "Trace an HTTP request through Spring Security's servlet filter chain before hitting `@RestController`",
                "Enforce stateless JWT validation cleanly without server-side session state",
                "Prevent privilege escalation with role-based method guards (`@PreAuthorize`)",
            ],
            "lesson_content": {
                "introduction": (
                    "**Spring Security** intercepts every incoming HTTP request via a chain of servlet filters *before* your controller code "
                    "ever executes. In stateless microservice APIs, a custom `OncePerRequestFilter` extracts the `Authorization: Bearer <jwt>` "
                    "header, verifies the cryptographic signature, and populates `SecurityContextHolder` for the current request."
                ),
                "explanation": """### 1. Security Golden Rules in Spring Boot
1. Always hash passwords with `BCryptPasswordEncoder` (adaptive work factor + random salt).
2. Always set `SessionCreationPolicy.STATELESS` when using JWT Bearer tokens.
3. Never trust client-supplied user IDs in request bodies when an authenticated `Principal` / JWT claim already exists!
""",
                "examples": [
                    {
                        "title": "Conceptual Stateless JWT Request Validation Flow",
                        "code": """public class SecurityFlowDemo {
    record AuthContext(String username, String role) {}

    static AuthContext verifyBearerHeader(String header) {
        if (header == null || !header.startsWith("Bearer ")) {
            throw new SecurityException("401 Unauthorized: Missing Bearer token");
        }
        return new AuthContext("honey_qis", "ROLE_STUDENT");
    }

    public static void main(String[] args) {
        AuthContext ctx = verifyBearerHeader("Bearer eyJhbGciOiJIUzI1NiJ9...");
        System.out.println("Authenticated: " + ctx.username() + " [" + ctx.role() + "]");
    }
}""",
                        "expected_output": """Authenticated: honey_qis [ROLE_STUDENT]""",
                        "explanation": "Illustrates filter-level Bearer token extraction setting user identity safely."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Where does Spring Security inspect Bearer JWT tokens before a `@RestController` method runs?",
                        "options": [
                            "Inside SQL queries",
                            "Inside the Servlet `SecurityFilterChain` (e.g., a `OncePerRequestFilter`)",
                            "Inside `toString()`",
                            "After HTTP response is sent"
                        ],
                        "correct_index": 1,
                        "explanation": "Servlet filters run ahead of Spring MVC controllers, rejecting unauthenticated calls at the perimeter."
                    }
                ],
            },
        },
        {
            "id": 3019,
            "slug": "java-testing-junit5-mockito",
            "name": "JUnit 5 Testing, Mockito & Testcontainers Integration",
            "order": 18,
            "difficulty": "intermediate",
            "icon": "🧪",
            "subtopics": [
                "Fast Unit Testing with JUnit 5 (`@Test`, `@ParameterizedTest`, `assertThrows`)",
                "Isolating Dependencies cleanly via Constructor Injection + Mockito (`@Mock`)",
                "Why H2 In-Memory DB Masks PostgreSQL Bugs -> Using Testcontainers",
                "Writing Deterministic, Flake-Free Automated Test Suites",
            ],
            "learning_objectives": [
                "Design services with Constructor Injection so unit tests run cleanly without Spring context boot",
                "Write parameterized JUnit 5 boundary tests covering nulls, empty inputs, and edge cases",
                "Verify production PostgreSQL SQL compatibility using Dockerized Testcontainers",
            ],
            "lesson_content": {
                "introduction": (
                    "Tests that take 10 minutes to run don't get run; tests that mock away real database queries miss PostgreSQL syntax bugs. "
                    "Clean Java backends combine **fast millisecond JUnit 5 + Mockito unit tests** (for business rules) with **Testcontainers** "
                    "(spinning up real ephemeral PostgreSQL containers) for repository verification!"
                ),
                "explanation": """### 1. Constructor Injection Makes Testing Effortless
Avoid field `@Autowired`! Constructor injection lets JUnit instantiate your service directly (`new OrderService(mockRepo, mockPayment)`) in <1 ms without starting Spring!
""",
                "examples": [
                    {
                        "title": "Plain Constructor-Injected Testable Service",
                        "code": """public class TestableServiceDemo {
    interface DiscountPolicy { double apply(double price); }

    static class PricingService {
        private final DiscountPolicy policy;
        PricingService(DiscountPolicy policy) { this.policy = policy; }
        double checkout(double amount) { return policy.apply(amount); }
    }

    public static void main(String[] args) {
        PricingService svc = new PricingService(p -> p * 0.90);
        System.out.println("Test Assertion Passed? " + (svc.checkout(100.0) == 90.0));
    }
}""",
                        "expected_output": """Test Assertion Passed? true""",
                        "explanation": "Constructor injection lets unit tests swap mock/lambda dependencies cleanly with zero framework overhead."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Why is Constructor Injection preferred over `@Autowired` field injection in Spring Boot services?",
                        "options": [
                            "Field injection doesn't compile in Java 21",
                            "Constructor injection supports `final` immutable fields and enables fast unit testing without Spring context",
                            "It doubles memory usage",
                            "It disables transactions"
                        ],
                        "correct_index": 1,
                        "explanation": "Constructor injection guarantees all required dependencies are non-null `final` fields and lets tests instantiate classes directly."
                    }
                ],
            },
        }
    ],
    7: [
        {
            "id": 3020,
            "slug": "java-gc-zgc-g1gc-tuning",
            "name": "G1GC vs Generational ZGC & OutOfMemory Diagnostics",
            "order": 20,
            "difficulty": "advanced",
            "icon": "🧹",
            "subtopics": [
                "Weak Generational Hypothesis: Why Most Objects Die Young (Eden -> Survivor -> Old)",
                "G1GC Regional Collection vs Java 21 Generational ZGC (Sub-Millisecond Pauses)",
                "Reading Heap Dumps (`jcmd`, Eclipse MAT) & Diagnosing Memory Leaks",
                "Thread Pool Leaks, Unclosed Streams & `ThreadLocal` Retention Bugs",
            ],
            "learning_objectives": [
                "Compare G1GC (default balanced) vs Generational ZGC (ultra-low pause latency) trade-offs",
                "Spot common Java memory leaks: static caches, uncleaned `ThreadLocal`, and unclosed connections",
                "Diagnose `OutOfMemoryError: Java heap space` vs `Metaspace` systematically",
            ],
            "lesson_content": {
                "introduction": (
                    "Even with Garbage Collection, Java applications CAN leak memory! Anytime an unused object remains reachable from a "
                    "**GC Root** (static maps, running thread locals, unclosed listeners), the collector is forbidden from freeing it.\n\n"
                    "Java 21 introduced **Generational ZGC (`-XX:+UseZGC -XX:+ZGenerational`)**, scaling multi-gigabyte heaps with pause times "
                    "consistently under **1 millisecond**!"
                ),
                "explanation": """### 1. Choosing a Modern Java 21 Collector
- **G1GC (`-XX:+UseG1GC`, Default)**: Excellent overall throughput and predictable ~10–50 ms pauses.
- **Generational ZGC (`-XX:+UseZGC -XX:+ZGenerational`)**: Concurrent relocation & colored pointers keeping pauses `< 1 ms` even on 64 GB heaps!
""",
                "examples": [
                    {
                        "title": "Inspecting Active Garbage Collectors & Memory Pools",
                        "code": """import java.lang.management.ManagementFactory;

public class GcInspector {
    public static void main(String[] args) {
        ManagementFactory.getGarbageCollectorMXBeans().forEach(gc ->
            System.out.println("GC Engine: " + gc.getName() + " | Collections: " + gc.getCollectionCount())
        );
    }
}""",
                        "expected_output": """GC Engine: G1 Young Generation | Collections: 0
GC Engine: G1 Old Generation | Collections: 0""",
                        "explanation": "Uses JMX `GarbageCollectorMXBeans` to inspect the active JVM collector engines at runtime."
                    }
                ],
                "quizzes": [
                    {
                        "question": "Can a Java program suffer a memory leak even though the JVM has automatic Garbage Collection?",
                        "options": [
                            "No, GC frees everything",
                            "Yes, whenever unused objects remain accidentally referenced by static maps, listeners, or uncleaned ThreadLocals",
                            "Only if using `int` primitives",
                            "Only on Windows"
                        ],
                        "correct_index": 1,
                        "explanation": "GC only reclaims unreachable objects; unintentional references from GC Roots (static fields, ThreadLocals) cause memory leaks."
                    }
                ],
            },
        },
        {
            "id": 3021,
            "slug": "java-observability-architecture",
            "name": "Observability: Structured Logs, Micrometer & OpenTelemetry",
            "order": 21,
            "difficulty": "advanced",
            "icon": "📡",
            "subtopics": [
                "The Three Pillars of Observability: Logs, Metrics & Distributed Traces",
                "MDC (Mapped Diagnostic Context) Request Correlation IDs",
                "Spring Boot Actuator & Micrometer Percentile Histograms (p50, p95, p99)",
                "OpenTelemetry Context Propagation Across Virtual Threads & HTTP",
            ],
            "learning_objectives": [
                "Propagate `traceId` / `requestId` across logs with SLF4J MDC for instant production debugging",
                "Explain why average latency hides outages and why p95/p99 histograms matter",
                "Monitor JVM health, HikariCP pool saturation, and GC pauses via Micrometer",
            ],
            "lesson_content": {
                "introduction": (
                    "When 10,000 concurrent requests fail on a live cluster, `System.out.println(\"Error here\")` is useless. Production "
                    "Java architectures emit **structured JSON logs** enriched with a correlation `traceId` (via MDC), real-time **Micrometer** "
                    "p99 latency timers exported to Prometheus/Grafana, and **OpenTelemetry** distributed spans across microservices!"
                ),
                "explanation": """### 1. Why Averages Lie & Percentiles Tell the Truth
If 99 users get responses in 10 ms and 1 user stalls for 10,000 ms, the average looks okay (~110 ms), while **p99 latency is 10 seconds**! Always monitor p95 and p99 alongside error rates.
""",
                "examples": [
                    {
                        "title": "Structured Request Correlation Telemetry Pattern",
                        "code": """import java.util.UUID;

public class ObservabilityDemo {
    public static void main(String[] args) {
        String traceId = UUID.randomUUID().toString().substring(0, 8);
        long startNs = System.nanoTime();
        // Simulated work
        long durationUs = (System.nanoTime() - startNs) / 1000;
        System.out.printf("{\"traceId\":\"%s\",\"endpoint\":\"/api/orders\",\"status\":200,\"latencyUs\":%d}%n",
                          traceId, durationUs);
    }
}""",
                        "expected_output": """{"traceId":"7a9c1b2e","endpoint":"/api/orders","status":200,"latencyUs":12}""",
                        "explanation": "Emits machine-parseable structured JSON telemetry tagged with a unique request trace ID."
                    }
                ],
                "quizzes": [
                    {
                        "question": "What are the Three Pillars of Production Observability in distributed Java systems?",
                        "options": [
                            "Arrays, Lists, and Maps",
                            "Logs, Metrics, and Distributed Traces",
                            "Loops, Functions, and Classes",
                            "HTML, CSS, and SQL"
                        ],
                        "correct_index": 1,
                        "explanation": "Structured Logs (events), Metrics (Prometheus/Micrometer counters/histograms), and Traces (OpenTelemetry spans) form complete observability."
                    }
                ],
            },
        }
    ],
}
