---
name: python-docx-safety
description: "Safe python-docx patterns when editing existing .docx files."
triggers:
  - "editing .docx with python-docx"
  - "docx corrupted after python-docx edits"
  - "resume docx modification"
---

# python-docx Safety

When editing existing `.docx` files with python-docx, some operations silently corrupt the document.

## Safe: Run-level text replacement

```python
# Replace specific text fragment (MOST RELIABLE — preferred for WPS docs)
for r in p.runs:
    if 'old' in r.text:
        r.text = r.text.replace('old', 'new')

# Full paragraph replacement (WARNING: fragile on WPS docs)
# WPS splits text across MANY runs — even after clearing all runs,
# full replacement often leaves ghost duplicates. Prefer fragment replace.
for r in p.runs:
    r.text = ''
p.runs[0].text = 'new content'
```

## WPS-generated docx: critical pitfalls

### Multi-run fragmentation
WPS splits paragraph text across dozens of tiny runs (one per "segment").
Setting `runs[0].text` after clearing all runs often leaves leftover text from
subsequent runs that weren't truly emptied. **Prefer fragment-based replacement**
over full-paragraph replacement when working with WPS documents.

### Index drift during batch edits
When editing multiple paragraphs in one save(), indices can shift if edits
create/delete runs unevenly. **Always save() then re-read with Document()
before a second batch.** If duplicate paragraphs appear, restore from backup.

## DEADLY: `p.text = '...'` setter

On docx from WPS, older Word, or with track-changes history, `paragraph.text`
creates ghost duplicate paragraphs instead of replacing. **Never use it.**

## DEADLY: Paragraph movement via OXml

Index shifts during loops corrupt which elements get copied. Results:
duplicated paragraphs, lost content, scrambled order.

## When to stop automating

Tell the user to do these in Word (30s vs 30min of debugging):
- Moving paragraphs between sections
- Inserting new paragraphs
- Deleting paragraph elements (clearing text is fine)

## Correct workflow

1. Copy template → output path
2. Only run-level text replacement
3. Structural changes → manual Word steps
4. Verify by reading back
