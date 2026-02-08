# How to Use These Files

## Setup (do this once, takes 2 minutes)

```bash
# 1. Create your project folder
mkdir lead-gen-system
cd lead-gen-system

# 2. Copy CLAUDE.md and BUILD_PLAN.md into this folder
#    (both files should be in the project root)

# 3. Initialize git
git init

# 4. Create virtual environment
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate          # Windows

# 5. Start Claude Code
claude
```

## Building the Project (the magic part)

Once inside Claude Code, just type:

```
Read BUILD_PLAN.md and execute the next incomplete phase.
```

That's it. Claude will:
1. Read the build plan
2. Find the first ❌ phase
3. Build everything in that phase
4. Update ❌ to ✅ when done

When it finishes, type the same thing again:

```
Continue with the next phase.
```

Repeat until all phases are ✅.

## Token-Saving Tips While Building

- After every 2-3 phases, type: `/compact`
- If Claude seems confused or slow, type: `/clear` then re-ask
- Stay on Sonnet (default) — don't switch to Opus
- If something breaks, say: `Fix the error in [filename]` (be specific!)
- Commit after each phase: `git add . && git commit -m "Phase X complete"`

## How Many Sessions Will This Take?

With the Pro plan (~45 messages per 5-hour window):

| Session | What you'll finish |
|---------|-------------------|
| Session 1 | Phases 1-4 (setup + core modules) |
| Session 2 | Phases 5-7 (utils + CLI + demo) |
| Session 3 | Phases 8-11 (data + tests + docs + polish) |

**Total: ~3 sessions over 1-3 days for a complete, portfolio-ready project.**

## After Project 1 Is Done

Create a new folder for Project 2, and I can generate a similar CLAUDE.md + BUILD_PLAN.md pair for the Content Repurposing Engine (or whichever project you want next).
