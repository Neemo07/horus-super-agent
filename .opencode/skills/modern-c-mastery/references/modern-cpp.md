# Modern C++ code style

Read before writing or reviewing C++. Models drift to C++98 habits; this is the correction.

**Precedence:** the repo's `.clang-format`, `.clang-tidy` and existing conventions win. Then use the project's configured standard (`/std:`, `CMAKE_CXX_STANDARD`); new projects use C++23 if the compiler supports it, else C++20. Never restyle code outside your task.

## Files
- Headers are `.h`, sources `.cpp`. New projects never use `.hpp`.
- `#pragma once`. Include what you use. No `using namespace` in headers.

## Ownership and lifetime
- Values first, then `std::unique_ptr`; `std::shared_ptr` only for real shared ownership.
- No owning raw pointers, no `new`/`delete`, no `malloc`/`free`. `T*` and `T&` only observe.
- Wrap every OS or C handle in RAII. Follow the rule of zero.
- A `std::string_view` or `std::span` must not outlive what it points at. Never store one from a temporary.

## Instead of the old form
| Old | Write |
|---|---|
| `T* p, size_t n` | `std::span<T>` |
| `const char*` / `const std::string&` read-only parameter | `std::string_view` (keep `std::string` where a terminator is needed) |
| out-parameters | return a struct or value |
| `bool` / `-1` / `nullptr` for failure | `std::optional<T>`, or `std::expected<T, E>` (C++23) |
| `NULL`, `0` as pointer | `nullptr` |
| `#define` constants and function macros | `constexpr`, `inline`, templates |
| plain `enum` | `enum class` |
| C casts | `static_cast`, `std::bit_cast`; `reinterpret_cast` only at ABI edges |
| C arrays | `std::array`, `std::vector` |
| `typedef` | `using` |
| index loops | range `for`, `std::ranges` algorithms |
| `sprintf`, stream chains | `std::format` / `std::print` when the compiler has them |
| `std::thread` + manual join | `std::jthread` |
| SFINAE | concepts |

## Types and functions
- Initialise at declaration. `const` by default; `constexpr` where possible.
- `[[nodiscard]]` on results that must be checked, `explicit` on one-argument constructors, `override` on overrides.
- `auto` when the type is obvious from the right side or unspeakable; spell it out otherwise.
- No narrowing: brace-init, `<cstdint>` widths at binary boundaries.
- Errors: follow the project's model (exceptions or `expected`). Do not mix, do not swallow.

## Verify
```
clang-tidy --config-file=<this folder>/clang-tidy.yaml -p build <changed files>
```
Skip this config when the repo has its own `.clang-tidy`. Compile with `/W4 /WX /permissive-` or `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror`, and run tests under sanitizers.
