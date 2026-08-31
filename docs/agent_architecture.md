# InsightFlow-AI Agent Architecture

## Overview

InsightFlow-AI is an AI-powered CI failure diagnosis and self-correction agent.

The agent analyzes CI/build failures, investigates the repository, generates a fix, applies the fix, runs tests, and retries when the fix fails.

## Agent Workflow

CI Failure Log
       |
       v
+-------------------+
|  Agent Controller |
+-------------------+
       |
       v
+-------------------+
|     Diagnoser     |
|      Gemini       |
+-------------------+
       |
       v
+-------------------+
|      Fixer        |
|      Gemini       |
+-------------------+
       |
       v
+-------------------+
|    Fix Applier    |
+-------------------+
       |
       v
+-------------------+
|     Verifier      |
|      Pytest       |
+-------------------+
       |
       v
   Tests Pass?
    /      \
  YES       NO
   |         |
   v         v
 DONE     Retry
             |
             v
        Re-diagnose
             |
             v
        Generate Fix
             |
             v
           Test

Maximum Attempts: 3