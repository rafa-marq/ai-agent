import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_files_info import available_functions
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python import run_python_file
from functions.write_file import write_file

def main():
    load_dotenv()
    
    args = sys.argv[1:]

    # Check if CLI prompt was provided
    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here"')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    # Check if --verbose flag was provided
    if args[-1] == "--verbose":
        verbose = True
        args.pop()
    else:
        verbose = False
    
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    
    user_prompt = " ".join(args)

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    
    # Loop the call to generate_content up to 20 times
    for _ in range(20):
        try:
            response = generate_content(client, messages, verbose, user_prompt)
        except Exception as e:
            if verbose:
                print(f"Error during iteration: {e}")
            break
        
        # If the model produced final text and there are no more tool calls, print and stop
        if (not response.function_calls) and response.text:
            print("Final response:")
            print(response.text)
            break

def generate_content(client, messages, verbose=False, user_prompt=""):
    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """
    
    response = client.models.generate_content(
        model='gemini-2.0-flash-001',
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt),
    )

    if verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print("Response:")

    # 1) Add the model's output (once)
    for candidate in response.candidates:
        messages.append(candidate.content)

    # 2) Handle tool calls (if any) and append tool responses as user messages
    for call in (response.function_calls or []):
        function_call_result = call_function(call, verbose=verbose)

        tool_msg = types.Content(
            role='user',
            parts=function_call_result.parts,
        )
        messages.append(tool_msg)

        if verbose:
            # Safely inspect the tool response
            fr = None
            if function_call_result.parts:
                part0 = function_call_result.parts[0]
                if hasattr(part0, "function_response") and part0.function_response:
                    fr = getattr(part0.function_response, "response", None)
            if fr is not None:
                print(f"-> {fr}")
            else:
                print("-> (no function_response.response found)")

    # If there were no tool calls, you can still print the text (if any)
    if not response.function_calls and response.text:
        print(response.text)
    
    return response

NAME_TO_FUNC = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    function_name = function_call_part.name
    kwargs = dict(function_call_part.args)
    kwargs["working_directory"] = "./calculator"

    func = NAME_TO_FUNC.get(function_name)
    
    if func is None:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    if function_name == "run_python_file":
        # rename wrong key to what your function expects
        if "directory" in kwargs and "file_path" not in kwargs:
            kwargs["file_path"] = kwargs.pop("directory")
        # ensure args exists as a list
        if "args" not in kwargs:
            kwargs["args"] = []

    if function_name == "get_file_content":
        if "directory" in kwargs and "file_path" not in kwargs:
            kwargs["file_path"] = kwargs.pop("directory")

    function_result = func(**kwargs)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

if __name__ == "__main__":
    main()