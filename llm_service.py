
from datetime import datetime
from config import GROQ_API_KEY, GROQ_MODEL


# Connect to Groq LLM
def llm_client():
    if not GROQ_API_KEY:
        return None

    try:
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=GROQ_MODEL,
            temperature=0.2,
            api_key=GROQ_API_KEY
        )
    except Exception as e:
        print("LLM initialization error:", e)
        return None


# Convert stored object strings into proper object names
def get_objects(frame):
    objects = frame.get("objects", "")

    if isinstance(objects, list):
        return [str(obj).strip().lower() for obj in objects]

    if isinstance(objects, str):
        return [
            obj.strip().lower()
            for obj in objects.split(",")
            if obj.strip()
        ]

    return []


# Check whether a frame was recorded at night
def is_night_frame(frame):
    timestamp = str(frame.get("timestamp", ""))

    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.hour >= 22 or dt.hour < 5
    except (ValueError, TypeError):
        return False


# Generate one-sentence mission summary
def mission_summary(frames):
    if not frames:
        return "No mission frames have been indexed yet."

    context = "\n".join(
        f'{f.get("timestamp", "Unknown time")} '
        f'{f.get("location", "Unknown location")}: '
        f'{f.get("description", "")}'
        for f in frames
    )

    llm = llm_client()

    if llm:
        try:
            prompt = f"""
You are a drone security analyst.

Summarise this mission in exactly one sentence.
Use only the evidence provided.
Mention any security concerns if present.

MISSION OBSERVATIONS:
{context}
"""
            response = llm.invoke(prompt)
            if response.content:
                return response.content

        except Exception as e:
            print("Summary generation error:", e)

    # Deterministic fallback
    people = sum(
        "person" in get_objects(f)
        for f in frames
    )

    vehicles = sum(
        any(obj in get_objects(f) for obj in ["truck", "van", "car"])
        for f in frames
    )

    night_frames = [
        f for f in frames if is_night_frame(f)
    ]

    return (
        f"The mission indexed {len(frames)} simulated frames, "
        f"including {people} people observations and "
        f"{vehicles} vehicle observations, with "
        f"{len(night_frames)} observations recorded at night."
    )


# Answer questions about mission observations
def ask_agent(question, frames, alerts):
    if not frames:
        return "No mission data is available. Please process the demo mission first."

    # Prepare evidence for the LLM
    context = "\n".join(
        f'Time: {f.get("timestamp", "Unknown")} | '
        f'Location: {f.get("location", "Unknown")} | '
        f'Description: {f.get("description", "")} | '
        f'Objects: {", ".join(get_objects(f))}'
        for f in frames
    )

    alert_text = "\n".join(
        str(a.get("message", "Security alert"))
        for a in alerts
    ) or "No alerts recorded."

    # Try Groq LLM first
    llm = llm_client()

    if llm:
        try:
            prompt = f"""
You are a Drone Security Analyst.

Answer the user's question using ONLY the mission evidence below.

Rules:
- Give clear and direct answers.
- Mention timestamps and locations when relevant.
- Never invent people, identities, events or facts.
- Distinguish observations from generated security alerts.
- If evidence is insufficient, say so.

FRAME OBSERVATIONS:
{context}

SECURITY ALERTS:
{alert_text}

USER QUESTION:
{question}
"""

            response = llm.invoke(prompt)

            if response.content:
                return response.content

        except Exception as e:
            print("Agent response error:", e)

    # Deterministic fallback if Groq is unavailable
    q = question.lower()

    # Night-time suspicious activity
    if any(word in q for word in [
        "night", "suspicious", "loiter", "standing",
        "still", "remaining", "remain"
    ]):
        night_frames = [
            f for f in frames
            if is_night_frame(f)
            and "person" in get_objects(f)
        ]

        if night_frames:
            result = [
                "Night-time person observations:"
            ]

            for f in night_frames:
                result.append(
                    f'- {f.get("timestamp")} at '
                    f'{f.get("location")}: '
                    f'{f.get("description")}'
                )

            if alerts:
                result.append(
                    "\nSecurity alerts generated:"
                )

                for a in alerts:
                    result.append(
                        f'- {a.get("severity", "Unknown")} severity: '
                        f'{a.get("message", "")}'
                    )

            return "\n".join(result)

        return "No suspicious nighttime person observations were found in the indexed frames."

    # Alert questions
    if "alert" in q:
        if alerts:
            return "\n".join(
                f'- {a.get("severity", "Unknown")} severity: '
                f'{a.get("timestamp", "")} at '
                f'{a.get("location", "")}. '
                f'{a.get("message", "")}'
                for a in alerts
            )

        return "No security alerts were recorded."

    # Truck questions
    if "truck" in q:
        hits = [
            f for f in frames
            if "truck" in get_objects(f)
        ]

        if hits:
            return "\n".join(
                f'- {f.get("timestamp")} at {f.get("location")}: '
                f'{f.get("description")}'
                for f in hits
            )

        return "No truck observations were found."

    # Vehicle questions
    if any(word in q for word in ["vehicle", "van", "car"]):
        hits = [
            f for f in frames
            if any(
                obj in get_objects(f)
                for obj in ["truck", "van", "car"]
            )
        ]

        if hits:
            return "\n".join(
                f'- {f.get("timestamp")} at {f.get("location")}: '
                f'{f.get("description")} '
                f'(Objects: {", ".join(get_objects(f))})'
                for f in hits
            )

        return "No vehicle observations were found."

    # Person questions
    if "person" in q or "people" in q:
        hits = [
            f for f in frames
            if "person" in get_objects(f)
        ]

        if hits:
            return "\n".join(
                f'- {f.get("timestamp")} at {f.get("location")}: '
                f'{f.get("description")}'
                for f in hits
            )

        return "No person observations were found."

    # Object questions
    if "object" in q or "detect" in q:
        objects = sorted({
            obj
            for f in frames
            for obj in get_objects(f)
        })

        return (
            "Objects detected: " + ", ".join(objects)
            if objects else "No objects were recorded."
        )

    # Default response
    return (
        "I can answer questions about detected objects, "
        "people, vehicles, truck events, nighttime activity "
        "and security alerts. Please ask a question about "
        "the indexed mission evidence."
    )
