
import re


def clean_text(text):
    """
    Clean unnecessary whitespace and remove the
    suspected 'z' bullet marker at the beginning of lines.
    """

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Replace tabs with spaces
    text = text.replace("\t", " ")

    lines = []

    for line in text.split("\n"):

        # Remove the suspected bullet marker only at line start
        line = re.sub(r"^(\s*)z\s+", r"\1", line)

        # Collapse repeated spaces
        line = re.sub(r" {2,}", " ", line)

        # Remove unnecessary leading/trailing spaces
        line = line.strip()

        lines.append(line)

    # Preserve line boundaries
    text = "\n".join(lines)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
