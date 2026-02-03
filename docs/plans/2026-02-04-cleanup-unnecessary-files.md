# Memory System Cleanup Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Remove unnecessary files from memory-system-deploy while preserving core functionality and important documentation.

**Architecture:**
- Keep core API files (api.py, memory_system_v2.py, config.py)
- Keep essential documentation (HOW_TO_USE.md, SETUP_GUIDE.md)
- Archive historical reports
- Remove temporary scripts and outdated docs
- Create archive directory for historical documents

**Tech Stack:** File system operations, Docker verification

---

## Task 1: Create Archive Directory Structure

**Files:**
- Create: `archive/` (for historical reports)
- Create: `archive/reports/` (for knowledge graph reports)

**Step 1: Create archive directories**

```bash
mkdir -p archive/reports
```

**Step 2: Verify creation**

Run: `ls -la archive/`
Expected: See `reports/` subdirectory

**Step 3: Create archive README**

Create: `archive/README.md`

```markdown
# Archive Directory

This directory contains historical documents and reports from the memory system development.

## Contents

- `reports/`: Knowledge graph and PO analysis reports (historical reference)
- Moved: 2026-02-04
```

**Step 4: Commit**

```bash
git add archive/README.md
git commit -m "docs: add archive directory structure"
```

---

## Task 2: Archive Historical Reports

**Files:**
- Move: `Purchase_Knowledge_Graph_Report.md` → `archive/reports/`
- Move: `Purchase_Po_Complete_Report.md` → `archive/reports/`
- Move: `SPD_Knowledge_Graph_Report.md` → `archive/reports/`
- Move: `FINAL_REPORT.md` → `archive/reports/`
- Move: `PROJECT_RECORD.md` → `archive/reports/`

**Step 1: Move report files**

```bash
mv Purchase_Knowledge_Graph_Report.md archive/reports/
mv Purchase_Po_Complete_Report.md archive/reports/
mv SPD_Knowledge_Graph_Report.md archive/reports/
mv FINAL_REPORT.md archive/reports/
mv PROJECT_RECORD.md archive/reports/
```

**Step 2: Verify moves**

Run: `ls -la archive/reports/`
Expected: See 5 report files

**Step 3: Commit**

```bash
git add archive/reports/
git commit -m "chore: archive historical reports"
```

---

## Task 3: Remove Temporary Python Scripts

**Files:**
- Remove: `batch_po_analysis_2.py`
- Remove: `build_spd_knowledge_graph.py`
- Remove: `cleanup_data.py`
- Remove: `continue_po.py`
- Remove: `continue_po_detailed.py`
- Remove: `correct_po_domain_understanding.py`
- Remove: `debug_po_storage.py`
- Remove: `diagnose_memory.py`
- Remove: `final_po_batch.py`
- Remove: `generate_spd_graphviz.py`
- Remove: `incremental_po_analysis.py`
- Remove: `systematic_po_analysis.py`
- Remove: `test_api.py`
- Remove: `test_chinese.py`
- Remove: `verify_knowledge.py`
- Remove: `build.log`

**Step 1: Remove temporary scripts**

```bash
rm batch_po_analysis_2.py
rm build_spd_knowledge_graph.py
rm cleanup_data.py
rm continue_po.py
rm continue_po_detailed.py
rm correct_po_domain_understanding.py
rm debug_po_storage.py
rm diagnose_memory.py
rm final_po_batch.py
rm generate_spd_graphviz.py
rm incremental_po_analysis.py
rm systematic_po_analysis.py
rm test_api.py
rm test_chinese.py
rm verify_knowledge.py
rm build.log
```

**Step 2: Verify removal**

Run: `ls *.py 2>/dev/null || echo "No Python files in root"`
Expected: No Python files in root directory

**Step 3: Commit**

```bash
git add .
git commit -m "chore: remove temporary analysis and test scripts"
```

---

## Task 4: Remove Outdated Documentation

**Files:**
- Remove: `QUICKSTART.md` (duplicate of HOW_TO_USE)
- Remove: `QUICK_REFERENCE.md` (duplicate)
- Remove: `DEPLOYMENT_STATUS.md` (outdated)
- Remove: `DEPLOYMENT_SUCCESS.md` (outdated)
- Remove: `DOCKER_GUIDE.md` (outdated)
- Remove: `DOCKER_UPDATE.md` (outdated)
- Remove: `ENCODING_ISSUE.md` (resolved)
- Remove: `ENCODING_EXPLAINED.md` (resolved)
- Remove: `spd_knowledge_graph.dot` (generated output)
- Remove: `spd_knowledge_graph_mermaid.md` (generated output)

**Step 1: Remove outdated docs**

```bash
rm QUICKSTART.md
rm QUICK_REFERENCE.md
rm DEPLOYMENT_STATUS.md
rm DEPLOYMENT_SUCCESS.md
rm DOCKER_GUIDE.md
rm DOCKER_UPDATE.md
rm ENCODING_ISSUE.md
rm ENCODING_EXPLAINED.md
rm spd_knowledge_graph.dot
rm spd_knowledge_graph_mermaid.md
```

**Step 2: Verify removal**

Run: `ls *.md`
Expected: Only `HOW_TO_USE.md` and `SETUP_GUIDE.md`

**Step 3: Commit**

```bash
git add .
git commit -m "chore: remove outdated and duplicate documentation"
```

---

## Task 5: Remove Deprecated Code Versions

**Files:**
- Remove: `memory-app/memory_system.py` (replaced by memory_system_v2.py)
- Remove: `memory-app/verify_cleanup.py` (temporary script)

**Step 1: Remove deprecated files**

```bash
rm memory-app/memory_system.py
rm memory-app/verify_cleanup.py
```

**Step 2: Verify remaining core files**

Run: `ls memory-app/*.py`
Expected: `api.py`, `config.py`, `memory_system_v2.py` present

**Step 3: Update api.py if needed**

Check: `grep "from memory_system" memory-app/api.py`
Expected: Uses `memory_system_v2` (already correct)

**Step 4: Commit**

```bash
git add memory-app/
git commit -m "chore: remove deprecated memory_system.py"
```

---

## Task 6: Clean Up External Test Files

**Files:**
- Remove: `D:/code/get_purchase_memories.py` (created during debugging)
- Remove: `D:/code/test_retrieve.py` (created during debugging)

**Step 1: Remove external test files**

```bash
rm /d/code/get_purchase_memories.py
rm /d/code/test_retrieve.py
```

**Step 2: Verify cleanup**

Run: `ls /d/code/*.py | grep -E "(get_purchase|test_retrieve)" || echo "Files removed"`
Expected: No matching files

**Step 3: Commit**

```bash
git add .
git commit -m "chore: remove external test files"
```

---

## Task 7: Verify System Functionality

**Files:**
- Test: HTTP API endpoints
- Test: Docker services

**Step 1: Check Docker services status**

Run: `docker ps`
Expected: See 5 containers running (neo4j, qdrant, redis, ollama, memory-api)

**Step 2: Test health endpoint**

Run: `curl http://localhost:8000/health`
Expected: `{"status": "healthy", ...}`

**Step 3: Test retrieve functionality**

Run:
```bash
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "purchase", "limit": 3}'
```
Expected: Returns 3 results with scores

**Step 4: Check logs for errors**

Run: `docker logs memory-api --tail 20`
Expected: No errors, clean logs

**Step 5: Document verification results**

Create: `CLEANUP_VERIFICATION.md`

```markdown
# Cleanup Verification Report

Date: 2026-02-04

## System Status
- Docker Services: ✅ All 5 containers running
- API Health: ✅ Healthy
- Retrieve Functionality: ✅ Working
- Logs: ✅ No errors

## Files Removed
- Temporary scripts: 16 files
- Outdated docs: 10 files
- Deprecated code: 2 files
- External tests: 2 files

## Files Preserved
- Core API: api.py, memory_system_v2.py, config.py
- Essential docs: HOW_TO_USE.md, SETUP_GUIDE.md
- Archived reports: 5 files in archive/reports/
```

**Step 6: Commit**

```bash
git add CLEANUP_VERIFICATION.md
git commit -m "docs: add cleanup verification report"
```

---

## Task 8: Update .gitignore

**Files:**
- Modify: `.gitignore`

**Step 1: Add ignore patterns**

Append to `.gitignore`:
```gitignore
# Temporary test files outside project
/code/get_purchase_memories.py
/code/test_retrieve.py

# Generated graph files
*.dot
*_mermaid.md
```

**Step 2: Commit**

```bash
git add .gitignore
git commit -m "chore: update .gitignore for cleanup"
```

---

## Summary

### Files to Archive (5)
- Purchase_Knowledge_Graph_Report.md
- Purchase_Po_Complete_Report.md
- SPD_Knowledge_Graph_Report.md
- FINAL_REPORT.md
- PROJECT_RECORD.md

### Files to Remove (30)
- 16 temporary Python scripts
- 10 outdated documentation files
- 2 deprecated code files
- 2 generated graph files

### Files to Keep (Core)
- docker-compose.yml
- HOW_TO_USE.md
- SETUP_GUIDE.md
- memory-app/api.py
- memory-app/memory_system_v2.py
- memory-app/config.py
- memory-app/example_usage.py
- memory-app/test_simple.py
- memory-app/requirements.txt
- memory-app/Dockerfile
- memory-app/.env.example

### Result
Clean project structure with:
- Core functionality preserved
- Essential documentation maintained
- Historical reports archived
- Temporary clutter removed
