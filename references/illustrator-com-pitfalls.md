# Windows COM + Adobe Illustrator ExtendScript Pitfalls & Hard Rules

Every rule below was discovered and verified on Windows + Adobe Illustrator 2025 (`v29.0.0`, `zh_CN` locale) running from an isolated agent shell environment. Violating any of these causes missing `[X]` glyphs, COM deadlocks, or `RPC_E_SERVERFAULT` crashes.

---

## 1. Windows Isolated WindowStation & Single-Instance COM Rule
- **Problem**: Agent `run_command` calls run in a non-interactive WindowStation, whereas DCOM (`svchost`) spawns `Illustrator.exe /Automation -Embedding` inside interactive `WinSta0`. Separate Python processes cannot attach via `GetActiveObject("Illustrator.Application")` (`MK_E_UNAVAILABLE`), while calling `Dispatch` from a second process while `Illustrator.exe` is running hits Illustrator's single-instance mutex (`0x80080005` / `-2146959355`).
- **Mandatory Solution**: Launch **one** persistent background daemon (`scripts/ai_com_daemon.py --queue-dir <dir>` with `IsDaemon=true`) and submit all `.jsx` jobs through `scripts/ai_submit.py`.
- **Clean Teardown**: If recycling `Illustrator.exe` (`Stop-Process`), always `Start-Sleep -Seconds 3` before reconnecting so Windows releases the global single-instance mutex; otherwise immediate relaunch throws `0x80080005`.

## 2. Document Lifecycle & Memory Hygiene
- Always close the generated document **after** exporting `.png`, `.pdf`, and `.ai`:
  ```javascript
  doc.saveAs(targetAiFile, aiOpts);
  doc.close(SaveOptions.DONOTSAVECHANGES);
  ```
- Keeping embedded-image `.ai` documents open across multiple batch renders bloats RAM and triggers Adobe Illustrator's modal `DataRecovery / Safe Mode` prompt if Illustrator is ever force-closed.
- **Never** call `app.executeMenuCommand('fitin')` in headless `/Automation` batch scripts; UI menu commands can block when no active window view is focused.

## 3. Illustrator 29.0 `RPC_E_SERVERFAULT` (`-2147417851`) & `RPC_S_CALL_FAILED` (`-2147023170`) Crash Triggers
1. **NEVER rotate a `TextFrame` that has per-character `baselineShift` runs**:
   - Calling `sc.rich_text(..., rotation=90)` (which mutates `tf.characters[i].characterAttributes.baselineShift` and then calls `tf.rotate(90)`) triggers `0x80010105` (`RPC_E_SERVERFAULT`) inside `DoJavaScript`.
   - **Rule**: Rotated Y-axis titles (`rotation=90`) MUST use plain `sc.text(..., rotation=90)` without `runs` (e.g. `"Operator amplitude r(M)"`, `"Relative L2 distance (%)"`). Place scientific multipliers like `×10⁻³` **horizontally** at the top of the Y-axis via `sc.rich_text(x_axis, y_top - 7, [("×10", {}), ("−3", {"sup": True})])` (*Nature*/*Elsevier* house style).
2. **NEVER apply >2-stop linear gradients with `item.rotate(..., fillGradients=true)` onto freeform `PathItem` polygons**:
   - Calling `grad.gradientStops.add()` (>2 stops) + gradient rotation on multi-vertex `poly` items crashes Illustrator 29.0 (`0x800706BE`).
   - **Rule**: Use 2-stop linear gradients only on `rect` items (e.g. `cuboid_3d` front faces). Build multi-tone icons (such as `flame_icon`) from 2–3 layered solid-color polygons, and fill `trapezoid` items with crisp solid pastel colors.
3. **Stick to 2-element `strokeDashes` arrays**:
   - Use `[3.2, 2.0]` or `[1.6, 1.6]` rather than 4+ element dash arrays.

## 4. Windows `ArialMT` / `TimesNewRomanPSMT` Missing-Glyph (`[X]`) Prevention
- **Characters MISSING in Windows `ArialMT` (render as `[X]` boxes!)**:
  - Unicode subscript digits/letters: `₀ ₁ ₂ ₃ ₄ ₅ ₆ ₇ ₈ ₉` (`U+2080..U+2089`)
  - Unicode superscript minus and digits (except `²`, `³`): `⁻ ⁰ ¹ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹`
  - Math congruence symbol: `≅` (`U+2245` — use `↔` or `≈` or `=` in figure labels!)
- **Characters SAFE in Windows `ArialMT`**:
  - Greek: `θ φ ψ ω ξ ρ τ ε ϑ λ μ σ Δ Φ Θ Ω`
  - Math & Arrows: `−` (`U+2212` minus), `± × ≤ ≥ ≠ ≈ ≡ ∈ ⊕ ← → ↔` and superscript `²` (`U+00B2`).
- **Mandatory Math Typography Rule**:
  - Render **every** subscript (`0..9`, `act`, `sil`, `null`, `ref`, `op`, `train`, `test`, `θ`, `φ`, `2`) and superscript (`−12`, `−5`, `−3`, `4`, `8`) via `sc.rich_text(x, y, [("base", {}), ("sub_or_sup", {"sub": True})])`, which uses standard ASCII characters styled with native Illustrator `characterAttributes.size` and `characterAttributes.baselineShift` inside a single editable `TextFrame`!

## 5. Layer Z-Order Discipline (`00_Canvas` $\to$ `05_Text`)
- `AISceneBuilder` sorts layer names lexicographically from bottom (`00_Canvas`) to top (`05_Text`):
  - `00_Canvas` $\to$ `01_Panels` $\to$ `02_Architecture` / `02_Medical_Images` $\to$ `03_Data` $\to$ `04_Arrows` $\to$ `05_Text`.
- **Legend Swatch Trap**: If you draw a legend card background on `layer="04_Arrows"`, every marker, line, or hatched bar swatch inside that legend MUST ALSO pass `layer="04_Arrows"` (remember `sc.marker(...)` defaults to `layer="03_Data"`, which would hide behind a `"04_Arrows"` white card!).
