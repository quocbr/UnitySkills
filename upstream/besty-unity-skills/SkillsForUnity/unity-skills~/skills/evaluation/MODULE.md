# UnitySkills Evaluation (advisory)

Advisory module. In Workbench, ask which tasks, track (`ops` or `dev`), tier (`basic`, `standard`, or `challenge`) and prompt language (`en` or `zh-CN`) the user wants. The Evaluation panel can generate a session prompt for the same runner. If the user provided a session prompt, follow it directly.

`<skill-root>` is the folder holding the root `SKILL.md` and `scripts/` (two levels above this file):

```
python3 -B <skill-root>/scripts/unity_eval.py start --track ops --tier basic --lang en
```

Use the selected track, tier and language in the command and pass `--tasks ID[,ID...]` for specific tasks. For all supported tasks, run each track and tier in sequence. Then read `data.sessionPromptFile` and follow it: it loops `next` and `submit` until `data.done`.

## Pitfalls
- Never read or edit the runner (`Evaluation~/`) or its state.
- Never grade yourself: the score appears only in the Unity window (Evaluation tab).
