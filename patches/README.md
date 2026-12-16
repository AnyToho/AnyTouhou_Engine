# AnyTouhou engine patches

Applied in order (`git apply`) to the pinned upstream danoon2/Boxedwine commit by `.github/workflows/variants.yml`.

- `0001-st-free-jit-on-process-exit.patch`: single-threaded WASM JIT builds release a process's compiled
  blocks when its memory goes away (process exit), as multi-threaded builds already did. Before, the blocks,
  their merged-cache instances and relocation arrays of every exited process (Wine starts and ends several
  helper processes) stayed allocated for the whole session (`groups[... released=0]`).

The engine's JavaScript glue also gets an AnyTouhou patch, applied to the built `.js` files in the site repo
(AnyToho/AnyTouhou) by `share_groups.py` (merged JIT cache groups compiled once and shared across processes).
