import re
from collections import Counter
from loader import load_pages


def explore_pages(pages):
    repeated_lines = Counter()
    isolated_numbers = []
    multiple_spaces = 0
    broken_words = []

    for page in pages:
        text = page["text"]
        source = page["source"]
        number = page["page"]

        lines = text.splitlines()
        unique_lines = set()

        for line in lines:
            line = line.strip()
            if line:
                unique_lines.add(line)

        repeated_lines.update(unique_lines)

        numbers = re.findall(r'(?m)^[ \t]*\d+[ \t]*$', text)

        for num in numbers:
            isolated_numbers.append((source, number, num.strip()))

        multiple_spaces += len(re.findall(r' {2,}', text))

        words = re.findall(r'\w+-\n\w+', text)
        broken_words.extend(words)

    print("Lignes répétées :")
    for line, count in repeated_lines.most_common(15):
        if count >= 2:
            print(line, ":", count, "pages")

    print("\nChiffres isolés :", len(isolated_numbers))
    print(isolated_numbers[:10])

    print("\nEspaces multiples :", multiple_spaces)

    print("\nMots coupés :", len(broken_words))
    print(broken_words[:10])


def clean_text(text):
    text = re.sub(r'inspiring\s+tunisia', '', text, flags=re.IGNORECASE)
    text = re.sub(r'(?m)^[ \t]*\d{1,2}[ \t]*$', '', text)
    text = re.sub(r'-\n(?=\w)', '-', text)
    text = re.sub(r'[ \t\u00a0]+', ' ', text)
    text = re.sub(r' *\n+', '\n', text)
    return text.strip()


def preprocess_pages(pages):
    cleaned_pages = []

    for page in pages:
        cleaned_pages.append({
            "source": page["source"],
            "page": page["page"],
            "text": clean_text(page["text"])
        })

    return cleaned_pages


if __name__ == "__main__":
    pages = load_pages()
    cleaned_pages = preprocess_pages(pages)

    print("Avant nettoyage :")
    print(pages[0]["text"][:500])

    print("\nAprès nettoyage :")
    print(cleaned_pages[0]["text"][:500])

    print("\nNombre de pages :", len(cleaned_pages))
