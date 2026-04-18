import json
import re
import os
from typing import Dict, List, Set, Tuple, Optional, Callable

class JargonJarCore:
    """
    Core logic for JargonJar, managing project-specific acronyms and abbreviations.
    Handles loading/saving terms, scanning documents for defined/undefined terms,
    and performing text transformations.
    """

    def __init__(self, terms_file_path: Optional[str] = None):
        """
        Initializes the JargonJarCore.
        Optionally loads terms from a specified JSON file.

        Args:
            terms_file_path (Optional[str]): Path to the JSON file storing terms.
        """
        self.terms: Dict[str, str] = {}
        self.terms_file_path: Optional[str] = terms_file_path
        if terms_file_path:
            self.load_terms(terms_file_path)

    def _get_terms_regex_pattern(self) -> Optional[str]:
        """
        Generates a regular expression pattern to find all defined terms.
        Terms are sorted by length in descending order to prioritize longer matches
        (e.g., "REST API" before "API") when using `re.sub` or `re.finditer`.

        Returns:
            Optional[str]: A regex pattern string, or None if no terms are defined.
        """
        if not self.terms:
            return None
        
        # Sort terms by length descending to ensure longer terms are matched first
        # This prevents issues where 'API' might be matched within 'REST API' prematurely.
        sorted_terms = sorted(self.terms.keys(), key=len, reverse=True)
        
        # Escape each term for regex use and join with '|' for OR logic,
        # enclosed in word boundaries (\b) to match whole words/phrases.
        return r'\b(' + '|'.join(re.escape(term) for term in sorted_terms) + r')\b'

    def load_terms(self, file_path: str):
        """
        Loads terms from a JSON file. If the file does not exist,
        the internal terms dictionary is initialized as empty.

        Args:
            file_path (str): The path to the JSON file containing the terms.

        Raises:
            ValueError: If the JSON format is invalid or not a dictionary of strings.
            FileNotFoundError: If the specified file does not exist (explicitly raised for clarity).
            RuntimeError: For other I/O errors during loading.
        """
        if not os.path.exists(file_path):
            self.terms = {} # Initialize empty if file not found
            self.terms_file_path = file_path # Set path for future saves
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                loaded_terms = json.load(f)
                if not isinstance(loaded_terms, dict) or not all(
                    isinstance(k, str) and isinstance(v, str) for k, v in loaded_terms.items()
                ):
                    raise ValueError("Terms file must contain a dictionary of string key-value pairs.")
                self.terms = loaded_terms
            self.terms_file_path = file_path # Update the stored path in case it changed
        except FileNotFoundError:
            # Although checked by os.path.exists, this catches race conditions or other issues
            raise FileNotFoundError(f"Terms file not found: {file_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format in terms file '{file_path}': {e}")
        except Exception as e:
            raise RuntimeError(f"An unexpected error occurred while loading terms from '{file_path}': {e}")

    def save_terms(self, file_path: Optional[str] = None):
        """
        Saves the current terms dictionary to a JSON file.
        If `file_path` is not provided, it uses the path set during initialization or last load.

        Args:
            file_path (Optional[str]): The path to save the terms to.

        Raises:
            ValueError: If no file path is specified and none was set previously.
            RuntimeError: For I/O errors during saving.
        """
        path_to_save = file_path if file_path else self.terms_file_path
        if not path_to_save:
            raise ValueError("No terms file path specified to save to.")

        # Ensure the directory for the file exists
        output_dir = os.path.dirname(path_to_save)
        if output_dir: # Only create if path is not just a filename
            os.makedirs(output_dir, exist_ok=True)

        try:
            with open(path_to_save, 'w', encoding='utf-8') as f:
                # Use indent for readability and ensure_ascii=False for proper UTF-8 output
                json.dump(self.terms, f, indent=4, ensure_ascii=False)
            self.terms_file_path = path_to_save # Update the stored path
        except Exception as e:
            raise RuntimeError(f"An error occurred while saving terms to '{path_to_save}': {e}")

    def add_term(self, acronym: str, full_form: str, overwrite: bool = False) -> bool:
        """
        Adds a new acronym and its full form to the dictionary, or updates an existing one.

        Args:
            acronym (str): The acronym (key) to add/update.
            full_form (str): The full form (value) corresponding to the acronym.
            overwrite (bool): If True, overwrites the term if it already exists.
                              If False and the term exists, it returns False without updating.

        Returns:
            bool: True if the term was added or updated, False if it existed and `overwrite` was False.

        Raises:
            ValueError: If acronym or full_form are empty strings.
        """
        if not acronym:
            raise ValueError("Acronym cannot be empty.")
        if not full_form:
            raise ValueError("Full form cannot be empty.")

        if acronym in self.terms and not overwrite:
            return False  # Term exists and overwrite is not allowed
        
        self.terms[acronym] = full_form
        return True

    def get_term(self, acronym: str) -> Optional[str]:
        """
        Retrieves the full form for a given acronym.

        Args:
            acronym (str): The acronym to look up.

        Returns:
            Optional[str]: The full form if found, otherwise None.
        """
        return self.terms.get(acronym)

    def list_terms(self) -> Dict[str, str]:
        """
        Returns a copy of all defined terms.

        Returns:
            Dict[str, str]: A dictionary of all acronyms and their full forms.
        """
        return self.terms.copy()

    def delete_term(self, acronym: str) -> bool:
        """
        Deletes a term from the dictionary.

        Args:
            acronym (str): The acronym to delete.

        Returns:
            bool: True if the term was deleted, False if it was not found.
        """
        if acronym in self.terms:
            del self.terms[acronym]
            return True
        return False

    def _process_file_lines(
        self, file_path: str, line_processor: Callable[[str, int], Dict[str, List[Tuple[int, int]]]]
    ) -> Dict[str, List[Tuple[int, int]]]:
        """
        Helper method to abstract common file processing logic.
        Reads a file line by line and applies a given processor function to each line.

        Args:
            file_path (str): The path to the file to process.
            line_processor (Callable): A function that takes a line of text (str) and its
                                       line number (int) and returns a dictionary of findings
                                       for that line: {term: [(line, col), ...], ...}.

        Returns:
            Dict[str, List[Tuple[int, int]]]: Accumulated findings from all lines.

        Raises:
            FileNotFoundError: If the specified file does not exist.
            RuntimeError: For other I/O errors during file processing.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        results: Dict[str, List[Tuple[int, int]]] = {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f, 1):  # Start line numbers from 1
                    line_findings = line_processor(line, i)
                    for term, positions in line_findings.items():
                        results.setdefault(term, []).extend(positions)
        except Exception as e:
            raise RuntimeError(f"Error processing file '{file_path}': {e}")
        return results

    def scan_file_for_undefined_acronyms(self, file_path: str) -> Dict[str, List[Tuple[int, int]]]:
        """
        Scans a file for potential acronyms (sequences of 2+ uppercase letters/numbers)
        that are not defined in the current terms dictionary.

        Args:
            file_path (str): The path to the text file to scan.

        Returns:
            Dict[str, List[Tuple[int, int]]]: A dictionary where keys are undefined acronyms
                                              and values are lists of (line_num, col_idx) tuples
                                              indicating their occurrences.
        """
        # Regex to find sequences of two or more uppercase letters or numbers, as whole words.
        # This is a common heuristic for identifying potential undefined acronyms.
        # Examples: API, HTML5, USB
        undefined_acronym_pattern = r'\b[A-Z0-9]{2,}\b'

        def _scan_line(line_content: str, line_num: int) -> Dict[str, List[Tuple[int, int]]]:
            found_in_line: Dict[str, List[Tuple[int, int]]] = {}
            for match in re.finditer(undefined_acronym_pattern, line_content):
                acronym = match.group(0)
                if acronym not in self.terms:
                    found_in_line.setdefault(acronym, []).append((line_num, match.start()))
            return found_in_line

        return self._process_file_lines(file_path, _scan_line)

    def scan_file_for_defined_terms(self, file_path: str) -> Dict[str, List[Tuple[int, int]]]:
        """
        Scans a file for occurrences of terms that are defined in the terms dictionary.

        Args:
            file_path (str): The path to the text file to scan.

        Returns:
            Dict[str, List[Tuple[int, int]]]: A dictionary where keys are defined terms
                                              and values are lists of (line_num, col_idx) tuples
                                              indicating their occurrences.
        """
        terms_pattern = self._get_terms_regex_pattern()
        if not terms_pattern:
            return {}  # No terms defined, so nothing to find.

        def _scan_line(line_content: str, line_num: int) -> Dict[str, List[Tuple[int, int]]]:
            found_in_line: Dict[str, List[Tuple[int, int]]] = {}
            for match in re.finditer(terms_pattern, line_content):
                term = match.group(0)
                found_in_line.setdefault(term, []).append((line_num, match.start()))
            return found_in_line

        return self._process_file_lines(file_path, _scan_line)

    def report_term_occurrences(self, file_paths: List[str]) -> Dict[str, Dict[str, List[Tuple[int, int]]]]:
        """
        Generates a comprehensive report of all defined term occurrences across multiple files.

        Args:
            file_paths (List[str]): A list of paths to text files to scan.

        Returns:
            Dict[str, Dict[str, List[Tuple[int, int]]]]: A dictionary where top-level keys are file paths,
                                                          and their values are dictionaries mapping defined terms
                                                          to lists of their (line_num, col_idx) occurrences within that file.
        """
        full_report: Dict[str, Dict[str, List[Tuple[int, int]]]] = {}
        for file_path in file_paths:
            try:
                occurrences = self.scan_file_for_defined_terms(file_path)
                if occurrences:
                    full_report[file_path] = occurrences
            except FileNotFoundError as e:
                # Log a warning and continue processing other files
                print(f"Warning: Skipping file '{file_path}' as it was not found. Error: {e}")
            except Exception as e:
                # Log other processing errors and continue
                print(f"Error processing '{file_path}' for occurrence report: {e}")
        return full_report

    def transform_text(self, text: str, transform_type: str) -> str:
        """
        Applies a specified transformation to a given text string.

        Args:
            text (str): The input text string to transform.
            transform_type (str): The type of transformation to apply.
                                  Must be 'expand_first' or 'replace_all'.

        Returns:
            str: The transformed text string.

        Raises:
            ValueError: If an unknown transform type is provided.
        """
        if not self.terms:
            return text

        terms_pattern = self._get_terms_regex_pattern()
        if not terms_pattern:
            return text

        if transform_type == 'expand_first':
            # Tracks terms that have already been expanded to ensure only the first instance is.
            expanded_terms: Set[str] = set()

            def expand_first_replacer(match: re.Match) -> str:
                acronym = match.group(0)
                if acronym not in expanded_terms:
                    full_form = self.terms[acronym]
                    expanded_terms.add(acronym)
                    return f"{full_form} ({acronym})"
                return acronym
            
            return re.sub(terms_pattern, expand_first_replacer, text)

        elif transform_type == 'replace_all':
            def replace_all_replacer(match: re.Match) -> str:
                acronym = match.group(0)
                return self.terms[acronym]
            
            # Use a lambda for the replacer for simplicity if it's stateless.
            # re.sub with a pattern built from sorted terms ensures correct replacement for overlapping terms.
            return re.sub(terms_pattern, replace_all_replacer, text)
        
        else:
            raise ValueError(f"Unknown transform type: '{transform_type}'. Expected 'expand_first' or 'replace_all'.")

    def expand_first_occurrence(self, text: str) -> str:
        """
        Expands the first occurrence of each defined acronym in the text with its full form in parentheses.

        Args:
            text (str): The input text string.

        Returns:
            str: The text with first occurrences expanded.
        """
        return self.transform_text(text, 'expand_first')

    def replace_all_occurrences(self, text: str) -> str:
        """
        Replaces all occurrences of defined acronyms in the text with their full forms.

        Args:
            text (str): The input text string.

        Returns:
            str: The text with all acronyms replaced by their full forms.
        """
        return self.transform_text(text, 'replace_all')

    def transform_file(self, input_file_path: str, output_file_path: str, transform_type: str):
        """
        Applies a specified transformation to the content of an input file
        and writes the result to an output file.

        Args:
            input_file_path (str): The path to the file to read content from.
            output_file_path (str): The path to the file where transformed content will be written.
            transform_type (str): The type of transformation ('expand_first' or 'replace_all').

        Raises:
            FileNotFoundError: If the input file does not exist.
            ValueError: If an unknown transform type is provided (propagated from `transform_text`).
            RuntimeError: For errors during file I/O or transformation.
        """
        if not os.path.exists(input_file_path):
            raise FileNotFoundError(f"Input file not found: {input_file_path}")

        try:
            with open(input_file_path, 'r', encoding='utf-8') as infile:
                content = infile.read()

            transformed_content = self.transform_text(content, transform_type)

            # Ensure the output directory exists
            output_dir = os.path.dirname(output_file_path)
            if output_dir: # Only create if there's a directory component
                os.makedirs(output_dir, exist_ok=True)

            with open(output_file_path, 'w', encoding='utf-8') as outfile:
                outfile.write(transformed_content)

        except Exception as e:
            raise RuntimeError(f"Error transforming file '{input_file_path}' to '{output_file_path}': {e}")