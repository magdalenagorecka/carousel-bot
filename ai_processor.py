import json
import anthropic
from config import ANTHROPIC_API_KEY

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """Jesteś ekspertem od tworzenia treści na Instagram.
Twoim zadaniem jest przekształcenie dostarczonej treści w strukturę karuzeli Instagram.
Zawsze odpowiadasz w języku polskim, chyba że treść jest po angielsku — wtedy tłumaczysz.
Karuzele mają być angażujące, zwięzłe i wartościowe."""


def generate_carousel_structure(content: str, source_type: str) -> dict:
    prompt = f"""Na podstawie poniższej treści ({source_type}) stwórz strukturę karuzeli Instagram.

TREŚĆ:
{content}

Odpowiedz TYLKO w tym formacie JSON (bez markdown, bez ```json):
{{
  "tytul": "krótki tytuł tematu (max 60 znaków)",
  "hook": "Slajd 1 — pierwsze zdanie które zatrzymuje przewijanie (max 120 znaków, intrygujące pytanie lub zaskakujący fakt)",
  "slajd_2": "kluczowy punkt #1 (max 150 znaków)",
  "slajd_3": "kluczowy punkt #2 (max 150 znaków)",
  "slajd_4": "kluczowy punkt #3 (max 150 znaków)",
  "slajd_5": "kluczowy punkt #4 lub podsumowanie (max 150 znaków, możesz pominąć jeśli zbędne)",
  "cta": "Ostatni slajd — wezwanie do działania (max 100 znaków, np. 'Zapisz na później! Co myślisz? Powiedz w komentarzu 👇')",
  "styl": "Minimalistyczny"
}}"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text.strip()
    # Extract JSON object if Claude added surrounding text
    import re
    match = re.search(r'\{[\s\S]*\}', text)
    if not match:
        raise ValueError(f"Brak JSON w odpowiedzi Claude: {text[:200]}")
    return json.loads(match.group(0))
