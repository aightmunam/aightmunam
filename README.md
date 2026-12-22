# Hi, I'm Munam 👋

*Senior software engineer. System design nerd. Figuring out how much of our work agents can do.*

On the design side: how the pieces fit, where they break, and what it costs to
change them later. On the agent side: what it takes to trust them with real
work. Not just code: triage, QA, audits, the report nobody wants to write.

## Opinions I hold (for now)

- **Agents read synonyms as different things.** One word for one meaning, one
  instruction per sentence. Vague prose gives vague behaviour.
- **Writing skills is easy. Choosing which one runs is hard.**
- **Approval prompts train people to click yes.** Agents should ask only before
  what they can't undo.
- **Never let an agent grade its own work.** Its mistakes sound as confident
  as its findings.
- **Two failed fixes means the premise is wrong.** Stop tweaking and question
  the approach.
- **Context is the bottleneck, not intelligence.** Long tasks survive on written
  handoffs, not on longer chats.

Tools I've built for this:
- [rig](https://github.com/aightmunam/rig): runs one copy of an app per git
  worktree, so parallel agents can each launch, test and prove their change
  without clashing.
- [dotfiles](https://github.com/aightmunam/dotfiles): one shared harness for
  Claude Code, Codex and Gemini CLI.
- [Shipping with Claude Code](https://github.com/aightmunam/claude-code-harness-engineering-talk): a talk on all of the above.

**In 2026 I'm exploring** unattended agents, multi-agent orchestration, evals,
and how system design changes when agents are part of the system.
Also learning German (I built [offline study apps](https://github.com/aightmunam/study-apps) for my exams).

<sub>Python · Django · FastAPI · Postgres · GCP · Terraform · Go · still stumbling my way through life, now with better tooling</sub>

[LinkedIn](https://www.linkedin.com/in/munam-malik/)
