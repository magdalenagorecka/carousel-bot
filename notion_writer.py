from notion_client import Client
from config import NOTION_TOKEN, NOTION_DATABASE_ID

notion = Client(auth=NOTION_TOKEN)


def _text_prop(value: str) -> dict:
    return {"rich_text": [{"text": {"content": value or ""}}]}


def save_carousel_to_notion(data: dict, source_url: str) -> str:
    """Zapisuje karuzelę do Notion. Zwraca URL strony."""
    properties = {
        "Tytuł": {"title": [{"text": {"content": data["tytul"]}}]},
        "Hook": _text_prop(data["hook"]),
        "Slajd 2": _text_prop(data["slajd_2"]),
        "Slajd 3": _text_prop(data["slajd_3"]),
        "CTA": _text_prop(data["cta"]),
        "Status": {"select": {"name": "Gotowy"}},
        "Styl": {"select": {"name": data.get("styl", "Minimalistyczny")}},
    }

    if data.get("slajd_4"):
        properties["Slajd 4"] = _text_prop(data["slajd_4"])
    if data.get("slajd_5"):
        properties["Slajd 5"] = _text_prop(data["slajd_5"])

    page = notion.pages.create(
        parent={"database_id": NOTION_DATABASE_ID},
        properties=properties,
        children=[{
            "object": "block",
            "type": "paragraph",
            "paragraph": {"rich_text": [{"text": {"content": f"Źródło: {source_url}"}}]},
        }],
    )

    page_id = page["id"].replace("-", "")
    return f"https://notion.so/{page_id}"


def update_canva_link(notion_page_url: str, canva_link: str):
    """Aktualizuje pole Canva Link na stronie Notion i ustawia status Opublikowany."""
    page_id = notion_page_url.split("/")[-1]
    notion.pages.update(
        page_id=page_id,
        properties={
            "Canva Link": {"url": canva_link},
            "Status": {"select": {"name": "Opublikowany"}},
        },
    )
