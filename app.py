"""Roblox Game Plan Generator — Gradio app."""

import json
import gradio as gr
from datetime import datetime
import markdown

from llm import chat_stream, chat, DEFAULT_MODEL
from session import new_session, save_session, load_session, list_sessions
from prompts import (
    conductor_system_prompt,
    next_field_to_collect,
    missing_fields,
    WELCOME_MESSAGE,
    GDD_SYSTEM,
    GDD_PROMPT,
    EPIC_PROMPT,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def markdown_to_html(text: str) -> str:
    """Convert markdown to HTML with styling."""
    html = markdown.markdown(text, extensions=['tables', 'fenced_code', 'codehilite'])
    return f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333;">
    {html}
    </div>
    """

def extract_collected_from_llm(collected: dict, user_msg: str, assistant_msg: str, next_field: str) -> dict:
    """Ask LLM to extract any newly provided field values from the conversation turn."""
    fields_needed = missing_fields(collected)
    if not fields_needed:
        return collected

    extract_prompt = f"""You are a data extractor. Given this conversation snippet, extract any game planning information provided.

USER SAID: {user_msg}
ASSISTANT SAID: {assistant_msg}

FIELDS STILL NEEDED (extract any of these if the user provided them):
{json.dumps({f: __import__('questions').FIELD_DESCRIPTIONS[f] for f in fields_needed}, indent=2)}

ALREADY COLLECTED:
{json.dumps(collected, indent=2)}

Respond ONLY with a JSON object containing the newly extracted fields.
- Use the exact field names from the list above
- Only include fields where the user clearly provided information
- If nothing new was provided, return {{}}
- For list fields (main_mechanics, characters_npcs), return a list of strings
- For dates, use YYYY-MM-DD format if possible, otherwise keep the user's words
"""
    try:
        result = chat(
            [{"role": "user", "content": extract_prompt}],
            temperature=0.1,
        )
        # strip markdown code fences if present
        result = result.strip()
        if result.startswith("```"):
            result = result.split("```")[1]
            if result.startswith("json"):
                result = result[4:]
        extracted = json.loads(result)
        if isinstance(extracted, dict):
            collected.update({k: v for k, v in extracted.items() if v})
    except Exception:
        pass
    return collected


def generate_documents(collected: dict) -> tuple[str, str]:
    """Generate GDD and development plan markdown."""
    collected_json = json.dumps(collected, indent=2)

    gdd_messages = [
        {"role": "system", "content": GDD_SYSTEM},
        {"role": "user", "content": GDD_PROMPT.format(collected_json=collected_json)},
    ]
    gdd = chat(gdd_messages, temperature=0.6)

    plan_messages = [
        {"role": "system", "content": GDD_SYSTEM},
        {
            "role": "user",
            "content": EPIC_PROMPT.format(
                collected_json=collected_json,
                start_date=collected.get("start_date", "TBD"),
                end_date=collected.get("end_date", "TBD"),
                hours_per_week=collected.get("hours_per_week", "TBD"),
            ),
        },
    ]
    plan = chat(plan_messages, temperature=0.6)

    return gdd, plan


# ---------------------------------------------------------------------------
# Chat logic
# ---------------------------------------------------------------------------

def respond(user_message: str, chat_history: list, session_state: dict):
    if not user_message.strip():
        yield chat_history, session_state, gr.update(), gr.update(), gr.update(), gr.update()
        return

    session_id = session_state.get("session_id")
    collected = session_state.get("collected", {})
    phase = session_state.get("phase", "gathering")
    history_msgs = session_state.get("history", [])

    # Add user + empty assistant messages (Gradio 6 messages format)
    chat_history = chat_history + [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": ""},
    ]

    if phase == "gathering":
        next_field = next_field_to_collect(collected)

        if next_field is None:
            session_state["phase"] = "generating"
            phase = "generating"
        else:
            system = conductor_system_prompt(collected, next_field)
            messages = [{"role": "system", "content": system}] + history_msgs + [
                {"role": "user", "content": user_message}
            ]

            assistant_response = ""
            for chunk in chat_stream(messages, temperature=0.7):
                assistant_response += chunk
                chat_history[-1]["content"] = assistant_response
                yield chat_history, session_state, gr.update(visible=False), gr.update(visible=False), gr.update(visible=False), gr.update()

            # Extract any data the user provided in this turn
            collected = extract_collected_from_llm(collected, user_message, assistant_response, next_field)

            # Update history
            history_msgs.append({"role": "user", "content": user_message})
            history_msgs.append({"role": "assistant", "content": assistant_response})

            if "CHECKLIST COMPLETE" in assistant_response:
                session_state["phase"] = "generating"
                phase = "generating"
            else:
                session_state["collected"] = collected
                session_state["history"] = history_msgs
                save_session(session_id, session_state)
                yield chat_history, session_state, gr.update(visible=False), gr.update(visible=False), gr.update(visible=False), gr.update(value="")
                return

    if phase == "generating":
        generating_msg = "🎉 **Amazing! I have everything I need!**\n\nGive me a moment to write your Game Design Document and Development Plan... this might take 30-60 seconds. ⚙️"
        chat_history[-1]["content"] = generating_msg
        yield chat_history, session_state, gr.update(visible=False), gr.update(visible=False), gr.update(visible=False), gr.update()

        try:
            gdd, plan = generate_documents(collected)
            print(f"DEBUG: Generated GDD ({len(gdd)} chars), Plan ({len(plan)} chars)")
        except Exception as e:
            print(f"DEBUG: Error in generate_documents: {e}")
            chat_history[-1]["content"] = f"❌ Error generating documents: {e}"
            yield chat_history, session_state, gr.update(visible=False), gr.update(visible=False), gr.update(visible=False), gr.update(value="")
            return

        session_state["phase"] = "done"
        session_state["gdd"] = gdd
        session_state["plan"] = plan
        print(f"DEBUG: Saving session {session_id} with documents")
        session_state["collected"] = collected
        session_state["history"] = history_msgs
        save_session(session_id, session_state)

        done_msg = "✅ **Your plan is ready!** Click the **📄 Your Game Documents** tab to see your Game Design Document and Development Plan!"
        chat_history[-1]["content"] = done_msg
        yield (
            chat_history,
            session_state,
            gr.update(value=markdown_to_html(gdd), visible=True),
            gr.update(value=markdown_to_html(plan), visible=True),
            gr.update(visible=True),
            gr.update(value=""),
        )


# ---------------------------------------------------------------------------
# Session management
# ---------------------------------------------------------------------------

def start_new_session():
    sid, data = new_session()
    return (
        [{"role": "assistant", "content": WELCOME_MESSAGE}],
        data,
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
    )


def load_existing_session(session_id: str):
    if not session_id:
        return None, None, None, None, None, "Please enter a session ID."

    data = load_session(session_id.strip())
    if not data:
        return None, None, None, None, None, f"Session '{session_id}' not found."

    history = data.get("history", [])
    # history is already stored as list of {"role", "content"} dicts
    chat_history = [msg for msg in history]

    phase = data.get("phase", "gathering")
    gdd = data.get("gdd", "")
    plan = data.get("plan", "")
    print(f"DEBUG: Loaded session {session_id}. GDD length: {len(gdd)}, Plan length: {len(plan)}")

    return (
        [{"role": "assistant", "content": WELCOME_MESSAGE}] + chat_history,
        data,
        gr.update(value=markdown_to_html(gdd) if gdd else "", visible=bool(gdd)),
        gr.update(value=markdown_to_html(plan) if plan else "", visible=bool(plan)),
        gr.update(visible=phase == "done"),
        f"✅ Loaded session: {session_id} (phase: {phase})",
    )


def get_session_list():
    sessions = list_sessions()
    if not sessions:
        return "No saved sessions yet."
    lines = ["**Saved Sessions:**\n"]
    for s in sessions:
        lines.append(f"- `{s['id']}` — {s['game_name']} *(last updated: {s['last_updated'][:10]})*")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

with gr.Blocks(title="Roblox Game Plan Generator") as demo:

    session_state = gr.State({})

    with gr.Column(elem_id="header"):
        gr.Markdown("# 🎮 Roblox Game Plan Generator")
        gr.Markdown("*Plan your dream Roblox game — step by step, with an AI guide!*")

    with gr.Tabs():
        # ---- Main chat tab ----
        with gr.Tab("🚀 Plan My Game"):
            chatbot = gr.Chatbot(
                label="Bloxy — Your Game Planning Guide",
                height=500,
                show_label=True,
            )

            with gr.Row():
                msg_input = gr.Textbox(
                    placeholder="Type your answer here and press Enter...",
                    show_label=False,
                    scale=5,
                )
                send_btn = gr.Button("Send 🚀", variant="primary", scale=1)

            with gr.Row():
                new_btn = gr.Button("🆕 Start New Session", variant="secondary")
                session_id_input = gr.Textbox(placeholder="Session ID (e.g. a1b2c3d4)", show_label=False, scale=2)
                load_btn = gr.Button("📂 Load Session", scale=1)

            load_status = gr.Markdown("")

        # ---- Documents tab ----
        with gr.Tab("📄 Your Game Documents"):
            gr.Markdown("Your documents appear here once all questions are answered.")

            with gr.Accordion("📋 Game Design Document (GDD)", open=True):
                gdd_output = gr.HTML(visible=False, elem_classes=["output-doc"])

            with gr.Accordion("🗓️ Development Plan & Epics", open=True):
                plan_output = gr.HTML(visible=False, elem_classes=["output-doc"])

            copy_notice = gr.Markdown(
                "💡 *Select all text in either section and copy it to save your plan!*",
                visible=False,
            )

        # ---- Sessions tab ----
        with gr.Tab("💾 Saved Sessions"):
            refresh_btn = gr.Button("🔄 Refresh Session List")
            sessions_display = gr.Markdown(get_session_list())

            gr.Markdown("---")
            gr.Markdown("To resume a session, copy its ID and paste it into the **Load Session** box on the Plan tab.")

    # ---- Event wiring ----

    def submit(user_msg, history, state):
        yield from respond(user_msg, history, state)

    send_btn.click(
        respond,
        inputs=[msg_input, chatbot, session_state],
        outputs=[chatbot, session_state, gdd_output, plan_output, copy_notice, msg_input],
    )

    msg_input.submit(
        respond,
        inputs=[msg_input, chatbot, session_state],
        outputs=[chatbot, session_state, gdd_output, plan_output, copy_notice, msg_input],
    )

    new_btn.click(
        start_new_session,
        outputs=[chatbot, session_state, gdd_output, plan_output, copy_notice, load_status],
    )

    load_btn.click(
        load_existing_session,
        inputs=[session_id_input],
        outputs=[chatbot, session_state, gdd_output, plan_output, copy_notice, load_status],
    )

    refresh_btn.click(get_session_list, outputs=sessions_display)

    # Auto-start new session on load
    demo.load(
        start_new_session,
        outputs=[chatbot, session_state, gdd_output, plan_output, copy_notice, load_status],
    )


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(__import__('os').getenv("PORT", "7861")),
        show_error=True,
        share=False,
        theme=gr.themes.Soft(primary_hue="blue", secondary_hue="orange"),
        css="""
        #header { text-align: center; padding: 1rem; }
        """,
    )
