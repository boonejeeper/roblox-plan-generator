"""Fixed question checklist. LLM works through these in order, using dynamic follow-ups only to clarify."""

from dataclasses import dataclass, field
from typing import Optional

REQUIRED_FIELDS = [
    "game_name",
    "game_genre",
    "core_game_loop",
    "win_condition",
    "main_mechanics",
    "world_setting",
    "characters_npcs",
    "target_players",
    "team_size",
    "monetization",
    "unique_feature",
    "start_date",
    "end_date",
    "hours_per_week",
]

FIELD_DESCRIPTIONS = {
    "game_name": "The name of the Roblox game",
    "game_genre": "Genre/type (obby, tycoon, simulator, roleplay, adventure, battle, etc.)",
    "core_game_loop": "What does the player DO every time they play? The main repeating action",
    "win_condition": "How does a player win, succeed, or feel satisfied?",
    "main_mechanics": "Up to 5 core gameplay mechanics or systems",
    "world_setting": "Theme and visual setting of the game world",
    "characters_npcs": "Main characters, enemies, or NPCs in the game",
    "target_players": "Who will play this game? Friends, public, age range?",
    "team_size": "Who is building this? Solo kid, kid + parent, small group?",
    "monetization": "Is this just for fun, or will it have Robux game passes/items?",
    "unique_feature": "One thing that makes this game special or different from others",
    "start_date": "When do you plan to start building?",
    "end_date": "When do you want the game to be finished and playable?",
    "hours_per_week": "How many hours per week can be spent on this project?",
}

QUESTION_ORDER = [
    ("game_name", "What do you want to call your Roblox game? (It can be a working title — you can change it later!)"),
    ("game_genre", "What TYPE of game do you want to make?"),
    ("world_setting", "What does the world look like? What's the theme and setting?"),
    ("core_game_loop", "What does the player DO every time they open the game? What's the main action they repeat?"),
    ("win_condition", "How does the player WIN or feel successful? What's the goal?"),
    ("main_mechanics", "What are the main game mechanics or systems? (List up to 5 — things like jumping, collecting, building, fighting, etc.)"),
    ("characters_npcs", "Are there any characters, enemies, or NPCs (computer-controlled people)? Describe them!"),
    ("unique_feature", "What's ONE thing that makes your game special or different from other Roblox games?"),
    ("target_players", "Who do you want to play this game? Just your friends? Everyone on Roblox? What age?"),
    ("team_size", "Who is going to BUILD this game? Just you? You and a parent? A few friends?"),
    ("monetization", "Will this game be totally free to play, or will you sell any special items or powers for Robux?"),
    ("start_date", "What date do you want to START building the game?"),
    ("end_date", "What date do you want the game to be DONE and ready to play?"),
    ("hours_per_week", "How many hours per week can your team spend working on this project?"),
]

GENRE_CHOICES = [
    "🏃 Obby (obstacle course)",
    "🏭 Tycoon (build and earn money)",
    "🌾 Simulator (grow/collect/upgrade things)",
    "🎭 Roleplay (pretend to be characters)",
    "⚔️ Adventure / RPG (explore and fight)",
    "🔫 Battle / Shooter",
    "😱 Horror / Escape room",
    "🏎️ Racing",
    "🏗️ Building / Sandbox",
    "🎲 Something else (describe it!)",
]

MONETIZATION_CHOICES = [
    "🆓 Totally free — just for fun!",
    "🎫 Game passes (one-time purchase for special powers)",
    "👕 Cosmetics only (hats, skins — no pay-to-win)",
    "🤷 Not sure yet",
]
