# RooCode Clean Pack for Local Mini Developer Team

This pack is intended to be extracted into the repository root that is opened as the VS Code workspace.

## Intended model mapping
Set sticky models in Roo as follows:
- Mini Architect -> qwen3.5:9b
- Mini QA -> qwen3.5:9b
- Mini Release Manager -> qwen3.5:9b
- Mini Implementer -> qwen3-coder:latest

Configure Ollama to use:
- http://192.168.1.160:11434

## What is included
- `.roomodes` custom project modes
- `.roorules` global rules
- `.roo/commands/` workflow commands
- `.roo/scripts/` helper scripts for verification and gh usage
- `memory-bank/` working state files

## Recommended workflow
1. Extract this archive to the repository root.
2. Reload the VS Code window.
3. Run:
   - `bash .roo/scripts/verify-pack.sh`
4. In Roo, confirm the custom modes appear.
5. Start with:
   - `/bootstrap-project <project brief>`
6. Then iterate with:
   - `/next-task`
   - `/implement-task T-###`
   - `/qa-task T-###`
   - `/ship-task T-###`

## Notes
- The pack is intentionally strict about task breakdown and QA.
- It contains a guard script that checks for conflict markers to avoid the diff error you hit.
