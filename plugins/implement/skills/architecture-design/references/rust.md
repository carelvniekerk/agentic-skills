# Architecture design for Rust

The Rust counterpart of the Python and TypeScript rules in `SKILL.md`.
It does not translate the object-oriented guide.
Rust has no inheritance, no garbage collector and no runtime reflection, and its compiler checks ownership, thread safety and exhaustiveness.
Those facts move many design decisions out of patterns and into types, so read this file as a different way of reaching the same goals: named forces, dependencies that point inwards and boundaries that a tool can check.
Read it in Phase 0 when the language is Rust, and keep it for Phases 2 to 5.
`patterns.md` and `architecture-checks.md` still apply for the forces, the costs and the language-neutral checks.
Their Python columns do not, and the table below replaces the idiom column.

## Contents

- Evidence tags
- Language default
- What changes in Rust
- Ports and the composition root
- Idiom to check first per pattern
- Layouts
- Boundary checks
- Rust practice
- Reviewer checks by topic
- Evidence limits

## Evidence tags

- `[probed]`: run on 2026-12-18 with cargo 1.97.0, and the result was read.
- `[docs]`: stated on a primary page (the Rust Book, the Rust API Guidelines, Rust Design Patterns) that was fetched on 2026-12-18.
The fetch tool summarised the page and did not return its full text.
- `[search]`: stated in a web page that a search returned on 2026-12-18, read from the result excerpt and not from the page.
- `[inferred]`: the author's reasoning from the Python guide and general practice, with no source behind it.
Treat an `[inferred]` row as a lead to test in the codebase, as the guide does for a `[Guessing]` mapping.

## Language default

Design for Rust edition 2024 in a cargo workspace, with a library crate that holds the logic and a thin binary crate that wires it `[inferred]`.
That split lets integration tests in `tests/` drive the public interface, which is where the acceptance criteria are checked.
Name the toolchain version in the design's constraints, because edition, `async fn` in traits and lint behaviour depend on it.
Design for a single crate with modules when the requirement is one small program, and say why a workspace would add nothing.

## What changes in Rust

These points decide the structure before any pattern is considered.
Each one replaces a habit from the Python and TypeScript guides.

1. Ownership is part of the design.
Decide which module owns each value, and let data flow as a tree of owned values with borrows for short reads `[inferred]`.
Shared mutable state (`Rc<RefCell<T>>`, `Arc<Mutex<T>>`) is a design smell that needs a named force, because it reintroduces the aliasing bugs that ownership removes `[search]`.
A `clone()` added to satisfy the borrow checker is a signal to change who owns the value `[docs]`.
The usual fixes are narrower borrow scopes, `mem::take` or `mem::replace` to move a value out, and `Rc` or `Arc` where ownership is truly shared, because cloning those copies a counter and not the data `[docs]`.
2. Composition replaces inheritance.
A struct holds its parts and delegates, and a trait states behaviour without carrying data `[search]`.
Do not design a class hierarchy `[docs]`, and do not use `Deref` to fake one: only smart pointers implement it, and it gives no subtyping, so traits of the inner type are not available on the outer one `[docs]`.
Where a wrapper must expose the inner type's behaviour, write forwarding methods or implement the trait for it `[docs]`.
3. Choose the dispatch deliberately.
A generic parameter with a trait bound gives static dispatch and is the default for a port that has one implementation in a given build.
An `enum` fits a closed set of variants that the crate owns.
A `dyn Trait` fits an open set, a runtime choice or a plugin point, at the price of a runtime lookup and of blocked inlining `[docs]`.
The Rust Book prefers generics when every element has the same concrete type, and trait objects when one collection holds different types `[docs]`.
Two questions settle most cases: whether the set of types is closed, and whether the code must downcast to the concrete type `[search]`.
4. Make invalid states unrepresentable.
Use an `enum` for variants and a newtype for an identifier or a unit.
Use typestate, with one type per state and transitions that consume `self`, when an operation is legal only in some states and the state is known at compile time.
The Rust Book compares it with the trait-object state pattern: typestate moves the rules into the compiler, and its cost is that transitions are no longer hidden inside one type, so callers rebind the value at every step `[docs]`.
When the state is only known at run time, use an `enum` field.
The compiler then rejects the illegal call: a method defined only on `Conn<Open>` is "not found" on `Conn<Closed>` `[probed]`.
Parse untrusted input into these types once, at the edge, and pass the typed values inward.
5. Errors are values and each layer owns its type.
A library crate returns a typed error enum, and the binary may collapse them at the edge.
`thiserror` and `anyhow` are new dependencies, so each goes through the dependency decision record `[inferred]`.
An enum that downstream crates match on needs `#[non_exhaustive]` if it may grow, and then a downstream `match` must carry a wildcard arm `[probed]`.
6. Thread safety is checked at compile time.
Sending an `Rc` to another thread is a compile error (`E0277`) `[probed]`, and the API guidelines ask that public types be `Send` and `Sync` where possible `[docs]`, so the design states which values cross threads and why they are `Send`.
The async runtime is a dependency decision taken at the composition root, and no domain module imports it `[inferred]`.
7. The crate is the unit of compilation and of enforcement.
Cargo rejects a dependency cycle between crates `[probed]`, and a crate that uses another crate without a `[dependencies]` edge fails to compile `[probed]`.
A design that puts each layer in its own crate therefore gets its dependency direction checked by the compiler, which the other two languages cannot do.
Modules inside one crate may import each other freely `[inferred]`, so a layering inside one crate needs a convention and a check.

## Ports and the composition root

Define a port as a trait owned by the inner crate, and let adapters in an outer crate implement it.
An adapter crate depends on the domain crate and never the other way round, and this compiles with the single edge from the adapter to the domain `[probed]`.
Give one sentence to what each port requires, and keep it small, because an adapter implements all of it.

Choose how the application layer holds a port:

- A generic parameter, `Service<R: Repo>`, for static dispatch.
It compiles to direct calls, the concrete type appears in the type of the service, and it is the default `[probed][search]`.
- `Arc<dyn Repo>` or `Box<dyn Repo>` when the concrete adapter is chosen at run time, for example from configuration, or when a collection holds different adapters.
Record the vtable cost and that the trait must be dyn compatible.
- An `async fn` in a trait is not dyn compatible (`E0038`) `[probed]`.
An async port that needs `dyn` therefore returns a boxed future or uses a helper crate, and either is a recorded decision `[inferred]`.
An async port held as a generic parameter needs neither.

Build the concrete types in one composition root, which is `main.rs` or a `build()` function that `main.rs` and the tests both call `[inferred]`.
Pass collaborators as constructor arguments, and do not construct an adapter inside a domain or application module.
Do not add a dependency injection crate without a named force.

Let the caller control where data is copied: take borrowed types in function arguments (`&str`, `&[T]`, `impl AsRef<Path>`) and return owned values unless a lifetime is the point `[docs]`.
Keep lifetimes off port traits unless the data truly borrows, because a lifetime parameter spreads through every implementor `[inferred]`.

## Idiom to check first per pattern

Run step 2 of the pattern gate with this table, then use the forces and costs in `patterns.md`.
All rows are `[inferred]` unless marked, and the `[search]` rows follow the Rust Design Patterns book, which lists Command, Interpreter, Newtype, RAII guards, Strategy, Visitor, Builder and Fold as its patterns.

| Pattern | Idiom to check first |
| --- | --- |
| Abstract Factory | A trait with associated types for the family, or a generic parameter bounded by it |
| Builder | `Default` with struct update syntax, a `new` that returns `Result`, and a builder with `self`-consuming methods only when construction has many optional steps `[search]` |
| Factory Method | A closure or function pointer argument, `impl Trait` as the return type, or `From`, `TryFrom` and `FromStr` |
| Prototype | `#[derive(Clone)]` |
| Singleton | Pass the value from the composition root, and use `OnceLock` or `LazyLock` only for a process-wide resource |
| Adapter | A struct or newtype that implements the port trait around the external type, and `From` for data conversion |
| Bridge | A generic parameter for the implementation, `struct Document<R: Renderer>` |
| Composite | A recursive `enum` with `Box` or `Vec<Self>` for the children |
| Decorator | A generic wrapper struct that implements the same trait as the type it wraps, and iterator adaptors |
| Facade | A module that re-exports a small surface with `pub use`, and `pub(crate)` for the rest |
| Flyweight | `Arc<T>` or `Rc<T>` over shared immutable data, and `Cow<'a, str>` |
| Proxy | A wrapper struct that implements the trait, and not `Deref`, which is an anti-pattern for polymorphism `[docs]` |
| Chain of Responsibility | Iterate over a slice of handlers and stop at the first `Some`, or use `ControlFlow` |
| Command | An `enum` of commands with a `match`, or a boxed `FnOnce` closure `[search]` |
| Interpreter | An `enum` for the syntax tree and a recursive `match` `[search]` |
| Iterator | The `Iterator` trait and `impl Iterator` return types |
| Mediator | A coordinating struct that owns the parts, or channels, and no back-references through `Rc<RefCell<T>>` |
| Memento | `Clone` of the state, or a serialisable snapshot, and RAII guards for scoped restoration `[search]` |
| Observer | Channels, or a list of boxed closures, and not shared mutable subscribers |
| State | Typestate when the state is known at compile time `[probed][docs]`, and an `enum` with a `match` when it changes at run time |
| Strategy | A generic parameter with a trait bound, or a closure, and `dyn` when it is chosen at run time `[search]` |
| Template Method | A trait with default methods and required methods |
| Visitor | An `enum` with an exhaustive `match`, and a visitor trait only for an open tree in a library `[search]` |

An exhaustive `match` over an `enum` is the Rust form of Visitor, State and Interpreter at once.
Adding a variant makes every `match` without a wildcard arm fail to compile (`E0004`) `[probed]`, which is the property those patterns try to achieve with classes.
Do not add a wildcard arm to a `match` that should fail when the set grows.

## Layouts

Record the choice in the design's decisions section with the alternatives, as for any structural decision.

1. One crate with modules.
A `lib.rs` re-exports the public interface, internal modules are private or `pub(crate)`, and `main.rs` is thin.
It suits a small program or a single bounded area.
Module privacy stops another crate from using a private module (`E0603`) `[probed]`, but it does not stop one module of the crate from importing another `[inferred]`.
2. A workspace with a crate per layer.
`domain` has no dependency on the others, `application` depends on `domain`, `adapters` depend on `domain` and perhaps on `application`, and the binary depends on all of them `[search]`.
It suits a system with a long life, several delivery channels or a team that needs the dependency rule enforced.
The cost is more `Cargo.toml` files, slower first builds and a visibility decision for every item that crosses a crate boundary, since `pub(crate)` no longer reaches it `[inferred]`.
3. A workspace by feature, with a shared kernel crate.
It suits several bounded areas in one deployable `[inferred]`.

For an application with an outer interface, the inward-pointing chain is the same as in the other languages: the delivery crate depends on the adapters, which depend on the application, which depends on the domain `[search]`.
State which rule the design adopts for the data layer, as `architecture-checks.md` requires.
Keep the domain crate free of `tokio`, a web framework and a database driver, and let it depend on standard library types and small data crates only `[inferred]`.

## Boundary checks

Record every boundary as a rule that a tool can run, and prefer the one that the compiler already enforces.

- A crate-per-layer design enforces direction through `[dependencies]`.
A crate that imports another without the edge fails to compile `[probed]`, and a cycle is rejected `[probed]`.
The check still needs a rule that nobody adds the forbidden edge, because adding `adapters` to the domain's `[dependencies]` is a legal edit unless it makes a cycle.
- A fitness function over `cargo metadata --offline --format-version 1 --no-deps` lists each package's dependencies, and `jq` can assert an allowed set.
This expression exits 0 when the package `a` depends only on crates in the list and 1 when it depends on anything else `[probed]`:

```bash
cargo metadata --offline --format-version 1 --no-deps \
  | jq -e '.packages[] | select(.name=="domain") | .dependencies | map(.name) | inside(["serde"])'
```

Run it as a test or as a step of the project's check script, and give the allowed list in the design.
The `dependencies` array includes development and build dependencies, so a rule on normal dependencies needs the `kind` field, which was not probed `[inferred]`.
- `cargo tree -p domain -e normal` prints the transitive dependency tree of one crate `[probed]`, and a reviewer can read it for a forbidden crate such as a database driver.
- `clippy.toml` can ban a type or a method with `disallowed-types` and `disallowed-methods`.
The ban applies to the whole crate that holds the file and not to one module `[probed]`, so it enforces a boundary only in a crate-per-layer design.
- A workspace `[lints]` table sets lint levels once for all crates, for example `unsafe_code = "forbid"` and `clippy::unwrap_used = "deny"`, and each member opts in with `workspace = true` `[probed]`.

Three tools were not installed or run: `cargo-deny`, `cargo-modules` and `cargo-machete`.
Do not name one as the boundary check without installing it and running it on a fixture that violates the rule.
A boundary inside a single crate has no compiler check, so the design either splits the crate or records the convention as unverified.
State in the design how a check proves that it bites: a fixture that adds the forbidden edge fails it.

## Rust practice

- Keep `unsafe` out of the design by default, and when it is needed, confine it to one module with a safe interface and a `// SAFETY:` comment per block `[inferred]`.
- Prefer an `enum` to a trait object for a closed set, and a generic to a trait object for a single implementation `[search]`.
- Treat `Rc<RefCell<T>>`, `Arc<Mutex<T>>` and repeated `clone()` as findings for the reviewer unless the design names the force `[search][docs]`.
- Use a newtype to give a primitive a distinct meaning and to hide an implementation type behind a public one `[docs]`.
- Seal a port trait that downstream crates must not implement, so that adding a method is not a breaking change `[docs]`.
- Derive `Debug`, `Clone`, `PartialEq` and `Default` where they are meaningful, and implement the standard conversion traits (`From`, `TryFrom`, `FromStr`) instead of inventing converter functions `[inferred]`.
- Keep the public interface small: `pub` for what other crates need, `pub(crate)` for the rest.
A public item is a promise, and a changed signature is a breaking change for every dependent crate `[inferred]`.
- Write documentation comments with `# Errors`, `# Panics` and `# Safety` sections on public items, and examples that use `?` and not `unwrap` `[docs]`.
- Test private behaviour in a `#[cfg(test)]` module beside the code, and test the public interface from `tests/`, which compiles as a separate crate and sees only the public items `[inferred]`.

## Reviewer checks by topic

| Topic | Checks from a diff | Checks from the design document |
| --- | --- | --- |
| Dependency direction | A new edge in a `Cargo.toml` that points outwards, a driver or framework crate in the domain, an adapter type named in a service | Crate-to-layer assignment, the rule adopted, who owns each port |
| Boundary checks | A loosened allowed list, a deleted `clippy.toml` entry, a new `#[allow]` on a boundary lint | A check exists for every boundary and a fixture shows that it bites |
| Ports | A service that builds a concrete adapter, a port trait that grows a method for one adapter | Ports as traits owned by the inner crate, one composition root, the dispatch choice and its reason |
| Ownership | New `Rc<RefCell<T>>`, `Arc<Mutex<T>>`, `clone()` in a loop, a lifetime added to a port | Who owns each value, and the force behind any shared mutable state |
| Types | A `String` or `u64` where a newtype or `enum` states the rule, a wildcard arm on an `enum` that should grow | Which invariants the types carry, and which stay as runtime checks |
| Errors | `unwrap()` or `expect()` outside tests, `anyhow` in a library crate, an error enum returned across a crate without `#[non_exhaustive]` where it may grow | The error type per layer and where errors collapse |
| Concurrency | A value that crosses threads without a stated reason, a runtime imported by the domain | The runtime and where it is chosen |
| Patterns | A trait hierarchy where an `enum`, a generic or a closure does, `Deref` used for polymorphism | The idiom column was checked for every candidate |

## Evidence limits

- Nothing in this file comes from a research brief of the kind behind `patterns.md`.
The compile-time facts were run on 2026-12-18 with cargo 1.97.0 on small fixtures, and the idioms, layouts and reviewer checks are the author's inference or come from search excerpts.
- The `[docs]` rows rest on the Rust Book (chapter 18), the Rust API Guidelines checklist and two anti-pattern pages of Rust Design Patterns, each read through a fetch tool that returns a summary.
The checklist page does not mention `#[non_exhaustive]`, so that row rests on the probe alone.
- The `[search]` rows rest on excerpts of discussions of dispatch trade-offs, a Rust patterns book and articles on hexagonal layouts in Rust, and none of those pages was read in full.
Their sources are listed below, and a recommendation that rests on one should say so in the design.
- The probes ran against cargo, and `rust-analyzer` could not be installed in the sandbox, so no editor behaviour was tested.
- The `cargo metadata` check was run on a two-crate fixture, not on a real workspace with feature-gated or renamed dependencies.
- `cargo-deny`, `cargo-modules` and `cargo-machete` were not run.
- The layout comparison rests on general practice and on blog-level sources, and no measurement of build time or maintenance cost sits behind it.

Sources searched on 2026-12-18:

- The Rust Book, trait objects and the state pattern: <https://doc.rust-lang.org/book/ch18-02-trait-objects.html> and <https://doc.rust-lang.org/book/ch18-03-oo-design-patterns.html>
- Rust API Guidelines checklist: <https://rust-lang.github.io/api-guidelines/checklist.html>
- Rust Design Patterns, the clone and `Deref` anti-patterns: <https://rust-unofficial.github.io/patterns/anti_patterns/borrow_clone.html> and <https://rust-unofficial.github.io/patterns/anti_patterns/deref.html>
- Effective Rust, item 12 on generics and trait objects: <https://www.lurklurk.org/effective-rust/generics.html>
- Comprehensive Rust, enum or `dyn`: <https://google.github.io/comprehensive-rust/idiomatic/polymorphism/enum-vs-dyn.html>
- Rust users forum, when to use dynamic dispatch: <https://users.rust-lang.org/t/when-to-use-dynamic-dispatch/50688>
- Hexagonal architecture in Rust with a crate per ring: <https://dev.to/llmgraph/hexagonal-architecture-in-rust-and-why-it-makes-your-codebase-legible-to-coding-agents-544a>
- Design Patterns and Best Practices in Rust, Evan Williams, Packt: <https://subscription.packtpub.com/book/programming/9781836209478/>
