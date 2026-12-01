# Anti-Slop Code Reference (Lane 2 — Examples & Patterns)

## 1. Inline One-Use Logic
```ts
// AI slop: one-use utility extracted "for clarity"
function isValidAge(age: number): boolean {
  return age >= 0 && age <= 150;
}
if (isValidAge(user.age)) { ... }

// Intentional: inline what is used once
if (user.age >= 0 && user.age <= 150) { ... }
```
Delete every indirection with a single caller:
- Single-implementation interfaces or abstract base classes (unless required by a real test seam or plugin contract).
- Wrapper functions that only rename an operator or call (`isPositive(x)` vs `x > 0`).
- Configurable parameters for values that never vary.
- Re-exports or shims for removed code.

*(Always verify callers with `graphify query` or `git grep` before deleting an existing helper.)*

## 2. Handle Errors That Can Actually Occur
```go
// AI slop: guarding against impossible internal states
func process(items []Item) error {
    if items == nil {
        return errors.New("nil items")
    }
    ...
}

// Intentional: trust the internal contract, handle reachable failures with context
func process(items []Item) error {
    for _, item := range items {
        if err := item.Validate(); err != nil {
            return fmt.Errorf("item %s: %w", item.ID, err)
        }
    }
    return nil
}
```
- Never re-validate already-validated internal inputs, wrap non-throwing calls in `try/catch`, swallow errors in empty `catch`/`except: pass`, or null-check values guaranteed by the type system.
- **Hard Safety Precedence:** Always keep validation at untrusted boundaries (HTTP/RPC, auth/RLS, file/network parsing) and C/C++ UB/overflow/allocation/ABI guards (`SIZE_MAX`, `static_assert`, sanitizers).

## 3. Intentional Comments Only
- **Delete:** `// increment counter`, `# Return the result`, `// loop through items`, `// check if user is valid`.
- **Keep:** Business rules, ordering invariants, concurrency constraints, or non-obvious trade-offs explaining *why*.

## 4. Mirror the Existing Codebase
Follow the repo's exact naming, structure, and error-handling idiom. Do not introduce a conflicting "better" pattern. When in doubt, write the naive, direct version first — if it works, passes tests, and reads clearly, stop.
