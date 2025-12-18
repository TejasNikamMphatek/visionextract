from typing import List, Dict


def group_words_into_lines(words: List[Dict], y_threshold: int = 15):
    """
    Groups OCR words into lines based on vertical proximity.

    Args:
        words: list of OCR words with bbox
        y_threshold: vertical distance threshold

    Returns:
        List of lines, each line is dict:
        {
            "text": str,
            "words": [...],
            "y": int
        }
    """

    if not words:
        return []

    # Sort words top-to-bottom, left-to-right
    words = sorted(words, key=lambda w: (w["bbox"][1], w["bbox"][0]))

    lines = []

    for word in words:
        word_y = word["bbox"][1]

        placed = False
        for line in lines:
            if abs(line["y"] - word_y) <= y_threshold:
                line["words"].append(word)
                placed = True
                break

        if not placed:
            lines.append({
                "y": word_y,
                "words": [word]
            })

    # Sort words left-to-right inside each line
    for line in lines:
        line["words"] = sorted(line["words"], key=lambda w: w["bbox"][0])
        line["text"] = " ".join(w["text"] for w in line["words"])

    return lines
