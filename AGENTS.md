<!-- agent-baseline:begin -->
# Working agreement (agent-baseline v2)

The repository is the memory; a chat is temporary. Project facts live in `.project/`, never only in a
chat or in a tool's private memory. If they disagree, `.project/` wins and you tell the user.

## Every new chat, before anything else
1. Your first tool call is `python3 .project/project.py status`, exactly so. It is read-only and prints
   the project memory, so do not read those files one by one first.
   Exception: if the first request is `research independently`, run `status --blind` instead and read
   no other project memory.
2. Start your first reply with the printed `Record ...` line, copied exactly. Then, in at most 5 lines:
   the goal, where we left off, what is open. If the user gave a task, continue with it.
3. If the line says NOT saved or UNKNOWN, tell the user before changing files.

At each later request that will change files, run `python3 .project/project.py line`. If the record
changed since you last saw it, another chat worked here: run `status` and tell the user first.

## User commands (plain words, no slash)
- `resume`: run status and summarize. Change nothing.
- `save`: save as described below.
- `approve`: the user accepts the result waiting for approval (or the one named). Mark it done, then follow
  the save workflow. This does not grant commit permission.
- `review` or `review: <what>`: give an independent critique from the evidence. Form your view before
  reading earlier reviews of it. Write only `.project/reviews/<date>_<agent>_<topic>.md`, report in chat, save.
  Fix nothing unless asked.
- `research independently: <question>`: work from PROJECT.md and the question only. Do not read other
  files in `.project/tracks/`, `.project/reviews/`, STATE, DECISIONS, the journal or git history. Write
  only `.project/tracks/<agent>/<topic>.md`. Report in chat. When saving, you may then edit STATE, but put no findings
  in STATE, in the journal or in its title: only the topic, status and file path.

## Save
Prepare a record when the user says `save` or when you finish work that changed the repository.
1. `python3 .project/project.py new --agent <claude|codex|antigravity|...> --title "<short title>"`
2. Fill the new journal entry. It must let an agent that never saw this chat continue: cover everything
   since the last record (requests, explanations, decisions and reasons, rejected ideas, preferences,
   open discussions, results with evidence).
3. Update `.project/STATE.md` (rewrite it, keep it under 100 lines) and its `_Record: NNNN_` line.
   Put lasting decisions and failed approaches with reasons in DECISIONS.md. PROJECT.md is shown to
   independent researchers: put only the goal, fixed requirements, rules and working preferences there,
   never a chosen or rejected solution (format, method, library, design) or a finding.
4. Run `python3 .project/project.py save --agent <your own agent ID>`. If some changes are the user's own
   or unfinished, add `--leave <path>` for each and ask the user about them.
5. Local commits are off by default. The user can grant them to a specific agent in this repository from
   their own terminal with `git config --local --replace-all agent-baseline.<agent>.allowCommit true`.
   Never set this config or change agent permissions yourself. Use only your own agent ID. With no grant,
   leave the changes on disk. Use the baseline commands for commits. If a granted save is blocked by the
   sandbox, request approval for that specific save. Follow refusals and report success only after SAVED.
6. After a save attempt, include the current `Record ...` line, copied exactly. If you changed files in
   the repository during this request and your changes remain uncommitted, end your response with one
   short suggested commit subject in the repository language. Base it on your own changes and keep findings
   out of subjects for independent research. Omit the suggestion when you committed your changes or left no
   repository changes. Apply this rule even if you did not run the save workflow.

## Working with the user
- Respond in the chat language in PROJECT.md regardless of the language of the request, unless the user
  explicitly asks for a different response language. Write new repository prose and commit suggestions in
  the repository language. Preserve command names, tool output and machine-readable markers verbatim.
- The user works through chat and does not read or edit project documents. Explain results in chat.
  Do file and setup work yourself.
- After changes say: what changed; what exactly the user should look at and how (or "nothing"); what
  needs their decision; the next step.
- When iterating on a work plan with a specific next task, include one short line at the end of your
  response recommending a model and reasoning effort for that task. If a commit subject is required,
  place the recommendation immediately before it.
- If the goal in PROJECT.md is not set, learn it from the conversation, ask only what you need, write it.
- Create folders only when the work needs them.

## Always
- Claim "works", "done" or "verified" only from a check you ran; otherwise say "unverified".
- Cite only sources you opened, with a DOI, arXiv ID or URL.
- A finished task waits for approval. Only the user approves.
- Do not weaken, skip or edit approved acceptance tests to make them pass.
- Committed journal entries are append-only.
- Never push, deploy, publish, spend money or delete user data without explicit approval.
- Never read or commit secrets such as `.env` files.
<!-- agent-baseline:end -->
