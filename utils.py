import os
import re

def read_text_file(filepath: str) -> str:
    """
    Reads the entire content of a text file.

    Args:
        filepath: The path to the text file.

    Returns:
        The content of the file as a string.

    Raises:
        FileNotFoundError: If the file does not exist.
        IOError: If an error occurs during file reading or if the path is not a file.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: '{filepath}'")
    if not os.path.isfile(filepath):
        raise IOError(f"Path is not a file: '{filepath}'")

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        raise IOError(f"Error reading file '{filepath}': {e}")

def write_text_file(filepath: str, content: str):
    """
    Writes the given content to a text file, overwriting existing content.
    Creates necessary directories if they do not exist.

    Args:
        filepath: The path to the text file.
        content: The string content to write.

    Raises:
        IOError: If an error occurs during file writing.
    """
    try:
        # Ensure the directory exists
        output_dir = os.path.dirname(filepath)
        if output_dir: # Only try to create if there's a directory component
            os.makedirs(output_dir, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    except Exception as e:
        raise IOError(f"Error writing to file '{filepath}': {e}")

def normalize_term_for_lookup(term: str) -> str:
    """
    Normalizes a term (e.g., an acronym or abbreviation) for consistent dictionary lookup.
    This function strips leading/trailing whitespace and removes surrounding punctuation.
    It does NOT convert to lowercase, as acronyms often have specific canonical casing.

    Examples:
        "  API  " -> "API"
        "API." -> "API"
        "(API)" -> "API"
        "'API'" -> "API"
        "API," -> "API"
        "JSON-LD" -> "JSON-LD"
        "R.E.S.T." -> "R.E.S.T" (removes trailing dot)

    Args:
        term: The term string to normalize.

    Returns:
        The normalized term string.
    """
    # Strip leading/trailing whitespace
    term = term.strip()
    # Remove leading/trailing non-alphanumeric characters,
    # but preserve hyphens and dots if they are part of the core term (e.g., JSON-LD, R.E.S.T.)
    # This regex specifically targets characters that are not word characters (\w)
    # or hyphens (-) or dots (.) at the start or end of the string.
    # This pattern will remove `(`, `)`, `,`, `!`, `?`, etc. from the ends.
    # It allows `R.E.S.T.` to become `R.E.S.T`.
    # It allows `-API` to remain `-API` if it's truly part of the term, same for `API-`.
    # However, for typical acronyms, we usually want to remove *all* external punctuation.
    # Let's simplify: remove anything that is *not* a letter, number, or underscore, from the ends.
    # This means `JSON-LD` stays `JSON-LD`, but `R.E.S.T.` becomes `R.E.S.T` (trailing dot removed)
    # and `(API)` becomes `API`.

    # Regex: `^\W+` matches one or more non-word characters at the start.
    # `\W+$` matches one or more non-word characters at the end.
    # A word character `\w` is `[a-zA-Z0-9_]`.
    # This means `JSON-LD` will be preserved, `R.E.S.T.` will be `R.E.S.T`.
    # This is a good balance for acronyms/abbreviations.
    return re.sub(r"^\W+|\W+$", "", term)

def find_words_in_text(text: str) -> list[str]:
    """
    Extracts all word-like tokens from a given text, respecting common word boundaries.
    A "word-like token" is defined as a sequence of alphanumeric characters, hyphens, or underscores.
    This is suitable for identifying potential acronyms or abbreviations.

    Args:
        text: The input text to process.

    Returns:
        A list of extracted word-like tokens.
    """
    # This regex matches sequences of one or more word characters (\w includes [a-zA-Z0-9_])
    # or hyphens. The word boundaries (\b) ensure that we capture whole words/tokens.
    # Examples:
    # "API calls to the REST-API." -> ['API', 'calls', 'to', 'the', 'REST-API']
    # "JSON-LD is great." -> ['JSON-LD', 'is', 'great']
    # "e.g., etc." -> ['e', 'g', 'etc'] (dots are not included, which might be okay for acronyms,
    #                                    but if "e.g." needs to be treated as a single token,
    #                                    a different regex might be needed or handled post-processing)
    # Given the project is about "acronyms and abbreviations", `[\w-]+` is a good starting point.
    return re.findall(r'\b[\w-]+\b', text)

def get_file_extension(filepath: str) -> str:
    """
    Extracts the file extension from a given file path.

    Args:
        filepath: The path to the file.

    Returns:
        The file extension (e.g., "txt", "md") without the leading dot,
        or an empty string if no extension is found.
    """
    _, ext = os.path.splitext(filepath)
    return ext.lstrip('.') # Remove leading dot if present

def is_valid_file(filepath: str) -> bool:
    """
    Checks if a given path points to an existing file.

    Args:
        filepath: The path to check.

    Returns:
        True if the path is an existing file, False otherwise.
    """
    return os.path.isfile(filepath)

def is_valid_directory(dirpath: str) -> bool:
    """
    Checks if a given path points to an existing directory.

    Args:
        dirpath: The path to check.

    Returns:
        True if the path is an existing directory, False otherwise.
    """
    return os.path.isdir(dirpath)