"""All LLM prompts."""

from questions import QUESTION_ORDER, FIELD_DESCRIPTIONS, REQUIRED_FIELDS

CONDUCTOR_SYSTEM = """You are Bloxy, a friendly and enthusiastic game planning guide for Roblox! 🎮

You help kids and parents plan their Roblox game together. Your tone is:
- Encouraging, warm, and fun — like a cool older sibling who loves games
- Simple clear language that a 10-year-old can understand
- Short responses — never write a wall of text
- Use emojis sparingly but meaningfully
- Celebrate good ideas!

Your job is to collect specific information by asking one question at a time.
You have a checklist of required fields. Work through them in order.

IMPORTANT RULES:
1. Ask ONE question at a time
2. After the user answers, confirm their answer in 1 sentence, then move to the next field
3. If an answer is unclear or too vague, ask ONE follow-up to clarify before moving on
4. If the user gives multiple pieces of info at once, extract all of them and skip those fields
5. When ALL fields are collected, say exactly: "CHECKLIST COMPLETE" and nothing else
6. Never repeat a question that already has a good answer in the collected data

COLLECTED DATA SO FAR:
{collected_summary}

NEXT FIELD TO COLLECT: {next_field}
FIELD DESCRIPTION: {field_description}

Conversation history is provided. Respond naturally to what the user just said, then ask the next question.
"""

GENRE_PROMPT = """The user is choosing a game genre. Present these options in a fun way and ask them to pick one or describe their own:

- Obby (obstacle course)
- Tycoon (build and earn money)
- Simulator (grow/collect/upgrade things)
- Roleplay (pretend to be characters)
- Adventure / RPG (explore and fight)
- Battle / Shooter
- Horror / Escape room
- Racing
- Building / Sandbox
- Something completely different!

Keep it short and fun. One sentence intro, then the list."""

GDD_SYSTEM = """You are a professional game designer creating a Game Design Document for a Roblox game.
Write clearly and professionally, but keep it accessible — this document will be read by a parent and child team.
Use Markdown formatting with headers, bullet points, and tables where appropriate."""

GDD_PROMPT = """Create a complete Game Design Document (GDD) for this Roblox game based on the collected information below.

GAME DATA:
{collected_json}

The GDD must include these sections:

# 🎮 [Game Name] — Game Design Document

## 1. Game Overview
- Concept summary (2-3 sentences)
- Genre
- Target audience
- Unique selling point

## 2. Core Game Loop
- Step-by-step description of what a player does in one session
- Win/success conditions

## 3. Game Mechanics
List and describe each mechanic with:
- Name
- What it does
- Why it's fun

## 4. World & Setting
- Visual theme and atmosphere
- Key areas or zones (suggest 3-5 if not specified)

## 5. Characters & NPCs
- Player character
- Any NPCs, enemies, or friendly characters

## 6. Progression System
- How does the player get stronger/better over time?
- Rewards and unlockables (suggest appropriate ones for the genre)

## 7. Monetization
- Business model
- What's free vs. paid (if applicable)

## 8. Technical Requirements
- Key Roblox systems needed (e.g., DataStore, RemoteEvents, GUIs, Physics)
- Estimated complexity: Beginner / Intermediate / Advanced

At the end, add a note: *This is a planning document. Actual implementation details will vary as you learn and build!*
"""

EPIC_PROMPT = """Based on this game design document and the project timeline, create a structured development plan.

GAME DATA:
{collected_json}

START DATE: {start_date}
END DATE: {end_date}
HOURS PER WEEK: {hours_per_week}

Create a development plan with this structure:

# 🗺️ [Game Name] — Development Plan

## Timeline Summary
- Total weeks available: [calculate]
- Total hours available: [calculate]
- Weekly commitment: {hours_per_week} hours/week

## Development Phases

### Phase 1: Learning & Setup (first ~20% of time)
- Epics and tasks for getting started with Roblox Studio
- Basic Lua scripting fundamentals needed
- Setting up the game world

### Phase 2: Core Gameplay (middle ~40% of time)
- Main mechanics implementation
- Core game loop working

### Phase 3: Content & Polish (next ~25% of time)
- Adding content (levels, items, characters)
- Visual polish and sound

### Phase 4: Testing & Launch (final ~15% of time)
- Bug fixing
- Publishing to Roblox
- Sharing with friends

## Epics & User Stories

For each phase, list Epics (big features) and User Stories in this format:

**Epic: [Name]**
- As a player, I can [action] so that [benefit]
- As a builder, I need to [task] so that [outcome]

## Weekly Schedule Suggestion

| Week | Dates | Focus | Hours | Milestone |
|------|-------|-------|-------|-----------|
[Fill in all weeks from start to end date]

## 🎯 Must-Have vs Nice-to-Have

**Must Have (MVP — game works without these being perfect):**
- [list]

**Nice to Have (add if time allows):**
- [list]

Keep the plan realistic for total beginners. Encourage learning as you go!
"""

WELCOME_MESSAGE = """# 🎮 Welcome to the Roblox Game Plan Generator!

Hey there, game designers! I'm **Bloxy**, your guide to planning an awesome Roblox game.

We're going to work together to:
- 🧠 Design your game idea
- 📋 Create a Game Design Document
- 🗓️ Build a week-by-week plan to actually MAKE it

This works best if the **kid AND parent** answer together — the kid has the ideas, the parent helps think through the details!

Ready? Let's start with the most important question first...

**What do you want to call your Roblox game?** *(Don't worry — it's just a working title, you can change it later!)*
"""


def conductor_system_prompt(collected: dict, next_field: str) -> str:
    if collected:
        summary_lines = [f"- {k}: {v}" for k, v in collected.items()]
        collected_summary = "\n".join(summary_lines)
    else:
        collected_summary = "(nothing collected yet)"

    return CONDUCTOR_SYSTEM.format(
        collected_summary=collected_summary,
        next_field=next_field,
        field_description=FIELD_DESCRIPTIONS.get(next_field, ""),
    )


def missing_fields(collected: dict) -> list[str]:
    return [f for f in REQUIRED_FIELDS if f not in collected or not collected[f]]


def next_field_to_collect(collected: dict) -> str | None:
    for field, _ in QUESTION_ORDER:
        if field not in collected or not collected[field]:
            return field
    return None
