# Modern TypeScript / JavaScript code style

Read before writing or reviewing TS/JS. Platform and browser APIs stay in this skill's main guide.

**Precedence:** the repo's lint, format and `tsconfig` settings win. Check the installed versions in the lockfile first; TypeScript 6 and 7 changed compiler defaults, so never copy a config from memory. Never restyle code outside your task.

## Language
- ES modules, `const` then `let`, never `var`. `===`. `?.` and `??` (not `||` for defaults).
- `async`/`await`; `Promise.all` for independent work. No floating promises.
- Non-mutating array methods (`map`, `toSorted`) unless mutation is the point.
- `AbortController` for cancellation and timeouts.
- Throw `Error` objects with `cause`. No empty `catch`.

## Types
- No `any`; use `unknown` and narrow. No `!` or `as` to silence an error.
- Validate data at trust boundaries (network, forms, env) and derive the type from the schema.
- Discriminated unions over optional-flag bags; check exhaustiveness with `never`.
- Prefer union literals to `enum`. `satisfies` to check without widening. `import type` for types.

## React (when present)
- Function components. Derive values during render; effects only sync with outside systems.
- Server data through the framework or query library, not `useEffect` + `useState`.
- Semantic elements first; every control keyboard reachable.

## New projects
Add to `compilerOptions`: `"strict": true, "noUncheckedIndexedAccess": true, "exactOptionalPropertyTypes": true, "noImplicitOverride": true, "noFallthroughCasesInSwitch": true, "verbatimModuleSyntax": true`.

## Verify
Run the project's typecheck, lint and tests. A passing build alone does not prove behaviour.
