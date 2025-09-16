import subprocess
import os

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not abs_file_path.startswith(abs_working_dir):
        return f'Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(abs_file_path):
        return f'File "{file_path}" not found'

    if not abs_file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        message = []
        result = subprocess.run(['python', abs_file_path] + args, capture_output=True, timeout=30, check=False, cwd=working_directory, text=True)
        if result.stdout:
            message.append(f"STDOUT: {result.stdout}")
        if result.stderr:    
            message.append(f"STDERR: {result.stderr}")
        if result.returncode != 0:
            message.append(f"Process exited with code {result.returncode}")
        if len(message) == 0:
            return "No output produced"
        return "\n".join(message)
    except Exception as e:
        return(f"Error: executing Python file: {e}")