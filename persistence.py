import json
import os

def load_jargon_data(filepath):
    """
    Loads JargonJar data from a JSON file.

    Args:
        filepath (str): The path to the JSON file containing the jargon data.

    Returns:
        dict: A dictionary representing the loaded jargon data, or an empty
              dictionary if the file does not exist or is empty.

    Raises:
        json.JSONDecodeError: If the file is not a valid JSON.
        FileNotFoundError: If the specified filepath does not exist.
        IOError: For other file-related errors.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Jargon data file not found at: {filepath}")

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            if not content:
                return {}  # Return empty dict for empty file
            return json.loads(content)
    except json.JSONDecodeError:
        raise json.JSONDecodeError(f"Error decoding JSON from file: {filepath}", content, 0)
    except IOError as e:
        raise IOError(f"Error reading file {filepath}: {e}")

def save_jargon_data(filepath, data):
    """
    Saves JargonJar data to a JSON file.

    Args:
        filepath (str): The path to the JSON file where the jargon data will be saved.
        data (dict): The dictionary containing the jargon data to be saved.

    Raises:
        IOError: For file-related errors during saving.
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except IOError as e:
        raise IOError(f"Error writing to file {filepath}: {e}")

def create_default_jargon_file(filepath):
    """
    Creates a default JargonJar JSON file with an empty structure.

    Args:
        filepath (str): The path where the default JSON file should be created.

    Raises:
        IOError: For file-related errors during creation.
    """
    default_data = {
        "terms": {},
        "metadata": {
            "created_at": None,
            "updated_at": None,
            "version": "1.0"
        }
    }
    save_jargon_data(filepath, default_data)

if __name__ == '__main__':
    # Example usage:
    default_filepath = 'jargon_data.json'

    # Create a default file if it doesn't exist
    if not os.path.exists(default_filepath):
        print(f"Creating default jargon data file at: {default_filepath}")
        create_default_jargon_file(default_filepath)

    # Load data
    try:
        jargon_dict = load_jargon_data(default_filepath)
        print("\nLoaded jargon data:")
        print(json.dumps(jargon_dict, indent=4))

        # Add some sample data
        if 'terms' in jargon_dict:
            jargon_dict['terms']['API'] = 'Application Programming Interface'
            jargon_dict['terms']['CLI'] = 'Command Line Interface'
            jargon_dict['terms']['SDK'] = 'Software Development Kit'

        # Save updated data
        save_jargon_data(default_filepath, jargon_dict)
        print(f"\nSaved updated jargon data to: {default_filepath}")

        # Load again to verify
        reloaded_jargon_dict = load_jargon_data(default_filepath)
        print("\nReloaded jargon data:")
        print(json.dumps(reloaded_jargon_dict, indent=4))

        # Test handling of non-existent file
        print("\nTesting loading non-existent file:")
        try:
            load_jargon_data("non_existent_file.json")
        except FileNotFoundError as e:
            print(f"Caught expected error: {e}")

        # Test handling of invalid JSON file (create a dummy invalid file)
        invalid_json_filepath = "invalid_jargon.json"
        with open(invalid_json_filepath, "w") as f:
            f.write("{'key': 'value'") # Missing closing brace
        print(f"\nTesting loading invalid JSON file: {invalid_json_filepath}")
        try:
            load_jargon_data(invalid_json_filepath)
        except json.JSONDecodeError as e:
            print(f"Caught expected error: {e}")
        finally:
            if os.path.exists(invalid_json_filepath):
                os.remove(invalid_json_filepath)

        # Test handling of empty file
        empty_filepath = "empty_jargon.json"
        with open(empty_filepath, "w") as f:
            pass # Create an empty file
        print(f"\nTesting loading empty file: {empty_filepath}")
        try:
            empty_data = load_jargon_data(empty_filepath)
            print(f"Loaded data from empty file: {empty_data}")
        except Exception as e:
            print(f"Caught unexpected error: {e}")
        finally:
            if os.path.exists(empty_filepath):
                os.remove(empty_filepath)

    except (FileNotFoundError, json.JSONDecodeError, IOError) as e:
        print(f"An error occurred during example usage: {e}")
    finally:
        # Clean up the created default file
        if os.path.exists(default_filepath):
            # os.remove(default_filepath)
            print(f"\nExample finished. Jargon data saved to {default_filepath}. You can inspect it.")