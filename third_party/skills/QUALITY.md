# Quality check: upstream vs keelyard
Every changed line in three SKILL.md files (first 60 diff lines each). Only layout differs.

## agent-skills/code-review-and-quality: 4593 -> 4566 tokens, 112 diff lines

```diff
--- upstream
+++ keelyard
@@ -5 +4,0 @@
-
@@ -7 +5,0 @@
-
@@ -9 +6,0 @@
-
@@ -15 +11,0 @@
-
@@ -23 +18,0 @@
-
@@ -27 +21,0 @@
-
@@ -37 +30,0 @@
-
@@ -52 +44,0 @@
-
@@ -65 +56,0 @@
-
@@ -78 +68,0 @@
-
@@ -89 +78,0 @@
-
@@ -104 +92,0 @@
-
@@ -119,6 +107,6 @@
-| Strategy | How | When |
-|----------|-----|------|
-| **Stack** | Submit a small change, start the next one based on it | Sequential dependencies |
-| **By file group** | Separate changes for groups needing different reviewers | Cross-cutting concerns |
-| **Horizontal** | Create shared code/stubs first, then consumers | Layered architecture |
-| **Vertical** | Break into smaller full-stack slices of the feature | Feature work |
+|Strategy|How|When|
+|-|-|-|
+|**Stack**|Submit a small change, start the next one based on it|Sequential dependencies|
+|**By file group**|Separate changes for groups needing different reviewers|Cross-cutting concerns|
+|**Horizontal**|Create shared code/stubs first, then consumers|Layered architecture|
+|**Vertical**|Break into smaller full-stack slices of the feature|Feature work|
@@ -131 +118,0 @@
-
@@ -141 +127,0 @@
-
@@ -143 +128,0 @@
-
@@ -153 +137,0 @@
-
@@ -167 +150,0 @@
-
@@ -180 +162,0 @@
-
@@ -185,7 +167,7 @@
-| Prefix | Meaning | Author Action |
-|--------|---------|---------------|
-| *(no prefix)* | Required change | Must address before merge |
-| **Critical:** | Blocks merge | Security vulnerability, data loss, broken functionality |
-| **Nit:** | Minor, optional | Author may ignore — formatting, style preferences |
-| **Optional:** / **Consider:** | Suggestion | Worth considering but not required |
-| **FYI** | Informational only | No action needed — context for future reference |
+|Prefix|Meaning|Author Action|
```

## superpowers/systematic-debugging: 2203 -> 2178 tokens, 102 diff lines

```diff
--- upstream
+++ keelyard
@@ -5 +4,0 @@
-
@@ -7 +5,0 @@
-
@@ -9 +6,0 @@
-
@@ -15 +11,0 @@
-
@@ -23 +18,0 @@
-
@@ -45 +39,0 @@
-
@@ -49 +42,0 @@
-
@@ -57 +49,0 @@
-
@@ -63 +54,0 @@
-
@@ -69 +59,0 @@
-
@@ -71 +60,0 @@
-
@@ -109 +97,0 @@
-
@@ -121 +108,0 @@
-
@@ -127 +113,0 @@
-
@@ -132 +117,0 @@
-
@@ -137 +121,0 @@
-
@@ -144 +127,0 @@
-
@@ -151 +133,0 @@
-
@@ -156 +137,0 @@
-
@@ -161 +141,0 @@
-
@@ -169 +148,0 @@
-
@@ -178 +156,0 @@
-
@@ -184 +161,0 @@
-
@@ -190 +166,0 @@
-
@@ -197 +172,0 @@
-
@@ -199 +173,0 @@
-
@@ -204 +177,0 @@
-
@@ -209 +181,0 @@
-
@@ -215 +186,0 @@
-
```

## chrome-devtools/a11y-debugging: 1375 -> 1360 tokens, 61 diff lines

```diff
--- upstream
+++ keelyard
@@ -5 +4,0 @@
-
@@ -7 +5,0 @@
-
@@ -15 +12,0 @@
-
@@ -17 +13,0 @@
-
@@ -20 +16 @@
-1.  Run the audit:
+1. Run the audit:
@@ -23 +19 @@
-2.  **Analyze the Summary**:
+2. **Analyze the Summary**:
@@ -26 +22 @@
-3.  **Review the Report (CRITICAL)**:
+3. **Review the Report (CRITICAL)**:
@@ -35 +30,0 @@
-
@@ -44 +38,0 @@
-
@@ -47,4 +41,4 @@
-1.  Navigate to the page.
-2.  Use `take_snapshot` to capture the accessibility tree.
-3.  **Check Heading Levels**: Ensure heading levels (`h1`, `h2`, `h3`, etc.) are logical and do not skip levels. The snapshot will include heading roles.
-4.  **Content Reordering**: Verify that the DOM order (which drives the accessibility tree) matches the visual reading order. Use `take_screenshot` to inspect the visual layout and compare it against the snapshot structure to catch CSS floats or absolute positioning that jumbles the logical flow.
+1. Navigate to the page.
+2. Use `take_snapshot` to capture the accessibility tree.
+3. **Check Heading Levels**: Ensure heading levels (`h1`, `h2`, `h3`, etc.) are logical and do not skip levels. The snapshot will include heading roles.
+4. **Content Reordering**: Verify that the DOM order (which drives the accessibility tree) matches the visual reading order. Use `take_screenshot` to inspect the visual layout and compare it against the snapshot structure to catch CSS floats or absolute positioning that jumbles the logical flow.
@@ -53,5 +47,4 @@
-
-1.  Locate buttons, inputs, and images in the `take_snapshot` output.
-2.  Ensure interactive elements have an accessible name (e.g., a button should not just say `""` if it only contains an icon).
-3.  **Orphaned Inputs**: Verify that all form inputs have associated labels. Use `evaluate_script` with the **"Find Orphaned Form Inputs" snippet** found in [references/a11y-snippets.md](references/a11y-snippets.md).
-4.  Check images for `alt` text.
+1. Locate buttons, inputs, and images in the `take_snapshot` output.
+2. Ensure interactive elements have an accessible name (e.g., a button should not just say `""` if it only contains an icon).
+3. **Orphaned Inputs**: Verify that all form inputs have associated labels. Use `evaluate_script` with the **"Find Orphaned Form Inputs" snippet** found in [references/a11y-snippets.md](references/a11y-snippets.md).
+4. Check images for `alt` text.
@@ -60 +52,0 @@
-
@@ -63,4 +55,4 @@
-1.  Use the `press_key` tool with `"Tab"` or `"Shift+Tab"` to move focus.
-2.  Use `take_snapshot` to capture the updated accessibility tree.
-3.  Locate the element marked as focused in the snapshot to verify focus moved to the expected interactive element.
-4.  If a modal opens, focus must move into the modal and "trap" within it until closed.
+1. Use the `press_key` tool with `"Tab"` or `"Shift+Tab"` to move focus.
+2. Use `take_snapshot` to capture the updated accessibility tree.
+3. Locate the element marked as focused in the snapshot to verify focus moved to the expected interactive element.
+4. If a modal opens, focus must move into the modal and "trap" within it until closed.
@@ -69 +60,0 @@
-
@@ -75 +65,0 @@
-
@@ -79 +68,0 @@
-
@@ -83 +71,0 @@
```
