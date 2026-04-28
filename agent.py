import discord
import requests
from config import *
from tools import search

# === NEW: Chroma memory ===
from chroma_memory import save_memory, get_relevant_memory

# === NEW: Task system (SQLite) ===
from memory import add_task, list_tasks, complete_task, get_priority_tasks

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


def ask_llm(prompt):
    r = requests.post(OLLAMA_URL, json={
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    })
    return r.json().get("response", "")


# === UPDATED: semantic memory prompt ===
def build_prompt(user, message):
    memory = get_relevant_memory(user, message)

    return f"""
You are a personal AI assistant with memory.

User: {user}

Relevant past memory:
{memory}

Message:
{message}

Rules:
- Use memory if relevant
- Be practical and helpful
"""


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


@client.event
async def on_message(message):
    if message.author == client.user:
        return

    user = str(message.author)
    content = message.content.lower()

    # ===== TASK COMMANDS =====
    if content.startswith("add task"):
        task_text = content.replace("add task", "").strip()
        priority = "normal"

        if "high" in task_text:
            priority = "high"
        elif "low" in task_text:
            priority = "low"

        add_task(user, task_text, priority)
        await message.channel.send(f"✅ Task added: {task_text}")
        return

    if content.startswith("list tasks"):
        tasks = list_tasks(user)
        if not tasks:
            await message.channel.send("No tasks.")
            return

        response = "\n".join([
            f"{t[0]}. {t[1]} ({t[2]})"
            for t in tasks
        ])
        await message.channel.send(response)
        return

    if content.startswith("complete task"):
        try:
            task_id = int(content.split()[-1])
            complete_task(user, task_id)
            await message.channel.send(f"✅ Completed task {task_id}")
        except:
            await message.channel.send("Invalid task ID")
        return

    if "what should i do" in content:
        tasks = get_priority_tasks(user)
        if not tasks:
            await message.channel.send("You have no tasks.")
            return

        response = "🔥 Top priorities:\n" + "\n".join([
            f"- {t[0]} ({t[1]})"
            for t in tasks
        ])
        await message.channel.send(response)
        return

    # ===== NORMAL AI =====
    prompt = build_prompt(user, content)
    response = ask_llm(prompt)

    # SEARCH TOOL
    if "search" in response.lower():
        results = search(content)
        response = ask_llm(f"{content}\n\nSearch results:\n{results}")

    # === UPDATED: semantic memory saving ===
    # === MEMORY SAVE ===
    if len(content) > 10:
        save_memory(user, f"User said: {content}")
        save_memory(user, f"AI replied: {response}")

    await message.channel.send(response[:2000])

client.run(DISCORD_TOKEN)
