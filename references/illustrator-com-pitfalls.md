# Windows COM + Adobe Illustrator ExtendScript Pitfalls & Hard Rules

Every rule below was discovered and verified on Windows + Adobe Illustrator 2025 (`v29.0.0`, `zh_CN` locale) running from an isolated agent shell environment. Violating any of these causes missing `[X]` glyphs, COM deadlocks, or `RPC_E_SERVERFAULT` / `RPC_S_SERVER_UNAVAILABLE` crashes.

---

## 1. Windows Isolated WindowStation, Wrapper Processes & Single-Instance COM Rule
- **Problem**: Agent `run_command` calls run in a non-interactive WindowStation, whereas DCOM (`svchost`) spawns `Illustrator.exe /Automation -Embedding` inside interactive `WinSta0`. Separate Python processes cannot attach via `GetActiveObject("Illustrator.Application")` (`MK_E_UNAVAILABLE`), while calling `Dispatch` from a second process while `Illustrator.exe` is running hits Illustrator's single-instance mutex (`0x80080005` / `-2146959355`).
- **Mandatory Solution**: Launch **one** persistent background daemon (`scripts/ai_com_daemon.py --queue-dir <dir>` with `IsDaemon=true`, outside the sandbox when DCOM requires interactive `WinSta0`) and submit all `.jsx` jobs **sequentially** (one job in flight at a time) through `scripts/ai_submit.py`.
- **Clean Teardown**: Portable/custom installs may spawn both `Illustrator.exe` and a wrapper like `illustrator 2025.exe`. Always match case-insensitively (`$_.ProcessName -match "(?i)illustrator"`) when stopping stale processes, and `Start-Sleep -Seconds 5` before reconnecting so Windows releases the global single-instance mutex.

## 2. Document Lifecycle, Pre-Unlinking & Memory Hygiene
- Unlink stale target `.ai`, `.pdf`, and `.png` files in Python **before** submitting a re-render job (`p.unlink()`) and sleep `1.5–3.0 s` between consecutive jobs so Illustrator's background PDF-compatibility indexer releases file handles cleanly.
- Always close the generated document **after** exporting `.png`, `.pdf`, and `.ai`:
  ```javascript
  doc.saveAs(targetAiFile, aiOpts);
  doc.close(SaveOptions.DONOTSAVECHANGES);
  ```
- **Never** call `app.executeMenuCommand('fitin')` in headless `/Automation` batch scripts.

## 3. Illustrator 29.0 `RPC_E_SERVERFAULT` (`-2147417851`) & `RPC_S_SERVER_UNAVAILABLE` (`-2147023174`) Crash Triggers
1. **NEVER rotate a `TextFrame` that has per-character `baselineShift` runs**:
   - Calling `sc.rich_text(..., rotation=90)` triggers `0x80010105` (`RPC_E_SERVERFAULT`) inside `DoJavaScript`.
   - **Rule**: Rotated Y-axis titles (`rotation=90`) MUST use plain `sc.text(..., rotation=90)` without `runs` and without raw ASCII underscore subscripts (write natural domain phrases such as `"Case TC DSC shift (pp)"`).
2. **NEVER apply `item.rotate(..., fillGradients=true)` onto items inside `GroupItem`s**:
   - Rotating linear gradients inside grouped polygons or grouped `cuboid_3d` faces destabilizes Illustrator 29.0 COM (`0x800706BA` / `0x800706BE`).
   - **Rule**: `AISceneBuilder.cuboid_3d` renders crisp 3-face solid bevel cuboids with a translucent top highlight band (zero gradient rotation, 100% crash-proof). For continuous colorbars, stack 20–24 thin solid-color `rect` bands.
3. **NEVER call `placed.embed()` inside a nested clipping `GroupItem` mid-loop**:
   - In Illustrator 29.0, `placed.embed()` replaces the `PlacedItem` and mutates group children, crashing subsequent `subG.clipped = true` or `saveAs` calls.
   - **Rule**: Keep `PlacedItem` clean inside `pdfCompatible = true` `.ai` documents (`ai_jsx_lib.py` handles this automatically), keep placed PNG dimensions reasonable (`440–680 px`), and always pass a valid hex string to `border_color` (pass the exact panel background hex `#FFFFFF` / `#FFFDF4` / `#F2F6FC` for frameless visual blending).
4. **Stick to 2-element `strokeDashes` arrays** (`[3.2, 2.0]` or `[2.4, 1.6]`).

## 4. Windows `ArialMT` / `TimesNewRomanPSMT` Missing-Glyph (`[X]`) Prevention
- **Characters MISSING or unsafe in Windows `ArialMT`**:
  - Unicode subscript digits/letters: `₀ ₁ ₂ ₃ ₄ ₅ ₆ ₇ ₈ ₉` (`U+2080..U+2089`)
  - Unicode superscript minus and digits (except `²`): `⁻ ⁰ ¹ ³ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹`
  - Set/math symbols `≅` (`U+2245`), `⊆` (`U+2286`), `⊂` (`U+2282`), `∖` (`U+2216`) — draw `⊆` and `∩` as pure 5-pt vector paths and use standard ASCII `\` for set difference!
- **Characters SAFE in Windows `ArialMT`**:
  - Greek: `θ φ ψ ω ξ ρ τ ε ϑ λ μ σ δ Δ Φ Θ Ω`
  - Math & Arrows: `−` (`U+2212` minus), `± × ≤ ≥ ≠ ≈ ≡ ∈ ⊕ ← → ↔ ↑ ↓` and superscript `²` (`U+00B2`).
- **Mandatory Math Typography Rule**:
  - Render **every** subscript and superscript via `sc.rich_text(x, y, [("base", {}), ("sub", {"sub": True})])`, which uses standard ASCII characters styled with native Illustrator `characterAttributes.size` and `characterAttributes.baselineShift` inside a single editable `TextFrame`.

## 5. Layer Z-Order Discipline (`00_Canvas` $\to$ `05_Text`)
- `AISceneBuilder` sorts layer names lexicographically from bottom (`00_Canvas`) to top (`05_Text`):
  - `00_Canvas` $\to$ `01_Panels` $\to$ `02_Architecture` / `02_Medical_Images` $\to$ `03_Data` $\to$ `04_Arrows` $\to$ `05_Text`.
- **Legend Swatch Trap**: If you draw a legend card background on `layer="04_Arrows"`, every marker, line, or swatch inside that legend MUST ALSO pass `layer="04_Arrows"`.
