
from pathlib import Path
import pymupdf

DATA = Path(__file__).resolve().parent / "data"
PAGES = {
    "Culture": [20, 21, 30, 31, 34, 35],
    "Sahara": [18, 20, 22, 24, 28, 30],
    "Rando": [24, 25, 26, 27, 30, 31],
}


def load_pages():
    pages = []
    for guide, numbers in PAGES.items():
        with pymupdf.open(DATA / f"{guide}.pdf") as pdf:
            for number in numbers:
                
                text = pdf[number - 1].get_text().strip()
                if not text:
                    raise ValueError(f"Page sans texte : {guide}, page {number}")
                pages.append({"source": guide, "page": number, "text": text})
    return pages


if __name__ == "__main__":
    pages = load_pages()
    for page in pages:
        print(page["source"], page["page"], len(page["text"]), "caractères")
    print(f"{len(PAGES)} guides, {len(pages)} pages sélectionnées")
    print(pages[0]["text"][:500])
