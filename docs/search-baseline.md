# Search Baseline Evaluation

## Purpose
Record the initial performance of the keyword-based knowledge search system.

## Test 1: Relevant Question
Question: Does Zalvantic offer FastAPI development?

Expected: Relevant FastAPI passages should be retrieved.

Actual: Relevant passages were returned from python_backend.md.

## Test 2: Unsupported Question
Question: Does Zalvantic provide medical treatment?

Expected: No relevant information found.

Actual: No relevant information found.

## Unit Tests
Command: python -m pytest -v

Result: 5 tests passed.

## Current Limitation
The current ranking method uses keyword overlap. It gives equal importance to every query keyword and can return loosely related passages.

BM25 and semantic retrieval will be evaluated in subsequent development stages.
