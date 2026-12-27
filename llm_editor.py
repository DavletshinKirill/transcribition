from openai import OpenAI

client = OpenAI()

def edit_transcript(text: str) -> str:
    prompt = (
        "Отредактируй текст транскрипта: "
        "добавь пунктуацию, разбей на абзацы, убери повторы, "
        "не меняй смысл и не добавляй новую информацию.\n\n"
        f"{text}"
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )

    return response.output_text.strip()
