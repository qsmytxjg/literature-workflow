---
name: sequencing-folder-organizer
description: Organizes and renames Sanger/ NGS sequencing result folders. Use when: (1) user mentions reorganizing sequencing folders in D:\1-PhD_Research\, (2) folder names like "YYYYMMDD-..." or "80-XXXXXXXX" need renaming, (3) user says to move sequencing results to experimental_result/sequencing_result/. Triggers on: "重命名", "sequencing", "测序结果", "ab1", "seq", " Sanger", "送样".
---

# Sequencing Folder Organizer

## Workflow

### Step 1: Scan — Always See Complete File Lists

```bash
# See real file timestamps (NOT folder name dates)
ls -la /mnt/d/1-PhD_Research/<folder>/

# See ALL files (never use head -5)
ls /mnt/d/1-PhD_Research/<folder>/
```

**Critical rules:**
- `head -5` is **never acceptable** — must see all files to determine naming
- Date comes from **file timestamps** (`ls -la`), not folder name
- If nested folder exists (e.g., `80-XXXXXXXX/80-XXXXXXXX/`), **keep as-is** — order numbers are for tracking, do NOT flatten

### Step 2: Determine Naming

**Rules by situation:**

| Situation | Action |
|-----------|--------|
| Has .ab1 AND .seq | Add `-ab1` and `-seq` suffix to distinguish |
| Has only .ab1 OR .seq | No suffix needed (no ambiguity) |
| Has multiple numbering ranges (bw43, bw45, bw47...) | Determine full range → `bw43-60` not `bw43+44` |
| Nested order-number folder | Keep structure, don't flatten |
| Has .dna files | Use dna file basename as content name |
| Has instruction.txt | Check for真实的日期信息 |

**Example naming:**
```
DNMT3-bw43+44-withSg.dna  →  DNMT3-bw43+46+...
  → Actual range: bw43 to bw60
  → Name: DNMT3-bw43-60-withSg  (NOT bw43+44)

Has both .ab1 and .seq:
  → 20260413-B16-...-ab1
  → 20260413-B16-...-seq
```

### Step 3: Move to Target

Target directory: `/mnt/d/1-PhD_Research/experimental_result/sequencing_result/`

```bash
mkdir -p /mnt/d/1-PhD_Research/experimental_result/sequencing_result/
mv <source> <target>/<new-name>
```

### Step 4: Delete Corresponding .zip

After moving, delete the source `.zip` if it exists:

```bash
rm -f /mnt/d/1-PhD_Research/<folder>.zip
```

## Decision Checklist

- [ ] Scanned ALL files (not head -5)
- [ ] Checked real timestamps from `ls -la`
- [ ] Determined if both .ab1 and .seq exist
- [ ] Understood full numbering range from all files
- [ ] Nested order folders → kept as-is
- [ ] Confirmed target directory exists
- [ ] Deleted corresponding .zip
