# Cross-references

## Naming reference targets

Name the elements you want to refer to using the following prefixes:

| Element | Name prefix | Example                                  |
| ------- | ----------- | ---------------------------------------- |
| Table   | `tab:`      | `:name: tab:mmu_registers`               |
| Figure  | `fig:`      | `:name: fig:mmu_address_xlate`           |
| Example | `ex:`       | `(ex:bitmap)=` above the example heading |
| Section | `sec:`      | `(sec:gamma)=` above the section heading |

Chapters don't need to be explicitly named. Refer to a chapter by its document
name, e.g. `via` for `via.md`.

## Referring to named targets

Refer to an element with its role and its name without the prefix. The role
renders the canonical reference form as one link:

| Element | Role         | Example                           | Rendered as                               |
| ------- | ------------ | --------------------------------- | ----------------------------------------- |
| Chapter | `{chapref}`  | `` {chapref}`via` ``              | Chapter 11, *Versatile Interface Adapter* |
| Table   | `{tableref}` | `` {tableref}`mmu_registers` ``   | Table 2.4                                 |
| Figure  | `{figref}`   | `` {figref}`mmu_address_xlate` `` | Figure 2.1                                |
| Example | `{exref}`    | `` {exref}`bitmap` ``             | Example 4.3                               |
| Section | `{secref}`   | `` {secref}`gamma` ``             | *Gamma correction*                        |

- Use the same syntax when listing several elements of the same kind:
  `` {tableref}`a`, {tableref}`b` and {tableref}`c` ``

- If a referenced section is in a different chapter, name the chapter too:

  - Preferred: `` {secref}`gamma` in {chapref}`vicky-misc` ``
  - When pressed for space: `` {chapref}`vicky-misc`: {secref}`gamma` ``
