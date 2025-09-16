import os
from .config import MAX_CHARS

def get_file_content(working_directory, file_path):

    # Verify that the file_path is inside the working_directory
    combined_path = os.path.join(working_directory, file_path)
    abs_file_path = os.path.abspath(combined_path)
    abs_wkdir_path = os.path.abspath(working_directory)
    
    if abs_file_path.startswith(abs_wkdir_path):
        pass
    else:
        return(f'Error: Cannot read "{file_path}" as it is outside the permitted working directory')

    # Verify that file_path is a file
    try:
        if os.path.isfile(abs_file_path):
            pass
        else:
            return(f'Error: File not found or is not a regular file: "{file_path}"')

        # Read the file and return its contents as a string
        with open(abs_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)

        if len(file_content_string) < MAX_CHARS:
            return(file_content_string)
        else:
            return(f'{file_content_string} [...File "{file_path}" truncated at 10000 characters]')
    except Exception as e:
        return(f"Error: {e}")
