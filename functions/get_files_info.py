import os
from google.genai import types

# Function to list the contents of a directory and see the file's metadata (name and size)
# Accepts a directory path and returns a string that represents the content of that directory
def get_files_info(working_directory, directory="."):

    # Join the two paths together safely (handles slashes) to create the full path where I intend to look
    combined_path = os.path.join(working_directory, directory)

    # Convert my combined path to an absolute path
    absolute_path = os.path.abspath(combined_path)

    # Get my working directory's absolute path
    wkdir_absolute_path = os.path.abspath(working_directory)

    # Verify that the target directory is safely inside the allowed working directory
    if absolute_path.startswith(wkdir_absolute_path):
        pass
    else:
        return(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')

    # Verify that the directory argument is actually a directory
    if os.path.isdir(absolute_path):
        pass
    else:
        return(f'Error: "{directory}" is not a directory')
    

    # Build and return a string representing the contents of the directory
    try:
        # List all the file and directory names inside the directory
        dir_contents = os.listdir(absolute_path)

        items = []
        for item in dir_contents:
            # 1. Get full path of the item
            item_path = os.path.join(absolute_path, item)
            # 2. Find out the item's size
            item_size = os.path.getsize(item_path)
            # 3. Determine if it's a file or a directory 
            is_dir = os.path.isdir(item_path)

            # Format output string and collect them in a list
            items.append(f'\n- {item}: file_size={item_size} bytes, is_dir={is_dir}')
    except Exception as e:
        return(f'Error: {e}')
        
    return("\n".join(items))

    # If any errors are raised by the standard library functions,
    # catch them and instead return a string describing the error.
    # Always prefix error strings with "Error:"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)   

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)  

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)  

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to the path which will be written or overwritten.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that should be added to the file.",
            ),
        },
    ),
)  

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)
    