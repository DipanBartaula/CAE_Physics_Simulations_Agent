import autogen
from config.agents_config import get_llm_config, CODE_GENERATOR_PROMPT, CODE_VALIDATION_PROMPT
import os
import tempfile
import re

class CodeGenerator:
    def __init__(self, enable_validation=True):
        self.llm_config = get_llm_config()
        self.generated_files = set()
        self.temp_dir = './code_execution_directory'
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Initialize agents
        self.generator = autogen.AssistantAgent(
            name="CodeGenerator",
            system_message=CODE_GENERATOR_PROMPT,
            llm_config=self.llm_config,
        )
        
        self.validator = autogen.AssistantAgent(
            name="CodeValidator",
            system_message=CODE_VALIDATION_PROMPT,
            llm_config=self.llm_config,
        )
        
        self.user_proxy = autogen.UserProxyAgent(
            name="UserProxy",
            human_input_mode="NEVER",
            code_execution_config=False,
        )
        
        self.enable_validation = enable_validation

    def _create_validation_chat(self, initial_code: str, context: dict) -> str:
            """Run an iterative validation chat between generator and validator until convergence"""
            print("\n=== Starting Validation Chat ===")
            
            best_code = initial_code
            no_improvement_count = 0
            max_no_improvement = 2  # Stop if no improvement for 2 rounds
            max_rounds = 5  # Maximum number of improvement rounds
            
            for round_num in range(1, max_rounds + 1):
                print(f"\n--- Validation Round {round_num} ---")
                
                # Create a new group chat for this round
                groupchat = autogen.GroupChat(
                    agents=[self.user_proxy, self.generator, self.validator],
                    messages=[],
                    max_round=3,  # validator -> generator -> validator
                    speaker_selection_method="round_robin",
                )
                
                manager = autogen.GroupChatManager(
                    groupchat=groupchat,
                    llm_config=self.llm_config
                )
                
                # Prepare the prompt using the existing structure
                prompt = f"""
                Please perform a thorough code review of the following Julia code with a focus on:

                1. **Syntax Validation**:
                - Verify all syntax is valid Julia
                - Check for missing or mismatched brackets, parentheses, and quotes
                - Ensure proper function and variable naming conventions

                2. **Type Safety**:
                - Check for type instabilities
                - Verify type annotations are correct and consistent
                - Look for potential type conversion issues
                - Ensure all variables are properly typed

                3. **Runtime Error Prevention**:
                - Identify potential division by zero
                - Check for array bounds violations
                - Look for uninitialized variables
                - Verify all required packages are included
                - Check for potential floating-point inaccuracies

                4. **Variable Initialization**:
                - Check for any uninitialized variables
                - Verify all variables are properly assigned before use
                - Look for potential scoping issues

                5. **Common Julia Pitfalls**:
                - Check for global variables in performance-critical sections
                - Verify type stability
                - Look for potential method ambiguities

                6. **Error Handling**:
                - Ensure proper try-catch blocks
                - Verify error messages are clear and helpful
                - Check for proper resource cleanup

                7. **Code Structure**:
                - Verify proper module imports
                - Check for missing or incorrect type annotations
                - Ensure consistent error handling patterns

                8.Error Representation
                -Change the error variable from e to err for better clarity
                -Added string() around err in the write operation to ensure proper string conversion
                -Fixed the indentation for better readability

                Context:
                - Purpose: {context.get('description', 'General physics simulation')}
                - Required Packages: {', '.join(context.get('required_packages', []))}
                - Round: {round_num} of {max_rounds}

                Code to review:
                ```julia
                {best_code}
                ```

                Please provide detailed feedback and suggest improvements.
                """
                
                # Run the chat for this round
                self.user_proxy.initiate_chat(
                    manager,
                    message=prompt,
                    silent=True
                )
                
                # Extract the latest code
                new_code = self._extract_final_code(groupchat.messages)
                if not new_code:
                    print("No valid code found in this round, keeping previous version")
                    no_improvement_count += 1
                    if no_improvement_count >= max_no_improvement:
                        print("Max rounds with no improvement reached, stopping validation")
                        break
                    continue
                
                # Simple scoring: prefer longer code (as a proxy for completeness)
                # You might want to enhance this with more sophisticated scoring
                new_score = len(new_code)
                best_score = len(best_code)
                
                if new_score > best_score:
                    print(f"Improvement found! Code length: {best_score} -> {new_score}")
                    best_code = new_code
                    no_improvement_count = 0
                else:
                    print("No significant improvement in this round")
                    no_improvement_count += 1
                    if no_improvement_count >= max_no_improvement:
                        print("Max rounds with no improvement reached, stopping validation")
                        break
            
            print("\n=== Validation Complete ===")
            return best_code




    def _extract_final_code(self, messages) -> str:
        """Extract the final code from chat messages, preferring the most recent valid code block"""
        code_pattern = re.compile(r"```(?:julia)?\n([\s\S]+?)\n```", re.MULTILINE)
        last_code = None
        
        # Process messages in reverse order (newest first)
        for msg in reversed(messages):
            if msg.get("role") == "assistant" and "content" in msg:
                content = msg["content"]
                matches = list(code_pattern.finditer(content))
                
                if matches:
                    # Get the last code block in the message
                    last_match = matches[-1]
                    code = last_match.group(1).strip()
                    
                    # Only consider non-empty code blocks
                    if code and len(code) > 10:  # Arbitrary minimum length to filter out small code snippets
                        last_code = code
                        print(f"Found valid code block ({len(code)} chars)")
                        break  # Stop at the first valid code block in the most recent message
        
        return last_code

    def _detect_required_packages(self, code: str) -> list:
        """Detect required Julia packages from code"""
        import_re = re.compile(r'^\s*(using|import)\s+([A-Za-z0-9_]+)', re.MULTILINE)
        return list(set(match.group(2) for match in import_re.finditer(code)))

    def _extract_latest_julia_code(self, messages):
        """
        Extract the latest Julia code block from conversation messages.
        """
        if not messages:
            print("No messages provided to extract code from")
            return None
            
        code_pattern = re.compile(r"```(?:julia)?\n([\s\S]+?)```", re.MULTILINE)
        print(f"\nExtracting code from {len(messages)} messages...")
        
        # Search messages in reverse order (newest first)
        for i, msg in enumerate(reversed(messages)):
            content = msg.get("content", "")
            role = msg.get("role", "unknown")
            print(f"\n--- Message {i+1} (role: {role}) ---")
            print(f"Content preview: {content[:200]}..." if len(content) > 200 else f"Content: {content}")
            
            matches = list(code_pattern.finditer(content))
            print(f"Found {len(matches)} code blocks in this message")
            
            for j, match in enumerate(matches, 1):
                code = match.group(1).strip()
                print(f"\nCode block {j} (length: {len(code)} chars):")
                print(code[:200] + ("..." if len(code) > 200 else ""))
                
            if matches:
                return matches[0].group(1).strip()
        return None

    def generate_julia_code(self, simulation_plan, user_requirements):
        """Generate Julia code with built-in validation"""
        print("Starting code generation...")
        print(f"Simulation Plan: {simulation_plan}")
        print(f"User Requirements: {user_requirements}")
        
        # First, generate the initial code
        prompt = f"Generate Julia code for: {simulation_plan}\n\nRequirements: {user_requirements}"
        print(f"\nSending prompt to generator:\n{prompt}")
        
        try:
            chat_result = self.user_proxy.initiate_chat(
                self.generator,
                message=prompt,
                max_turns=1
            )
            messages = chat_result.chat_history
            print(f"\nReceived {len(messages)} messages from generator")
            
            # Debug: Print raw messages
            for i, msg in enumerate(messages):
                print(f"\nMessage {i + 1} (role: {msg.get('role', 'unknown')}):")
                print(msg.get('content', 'No content'))
            
            initial_code = self._extract_latest_julia_code(messages)
            print("\nExtracted code:", initial_code if initial_code else 'None')
            
            if not initial_code:
                print("\nWarning: No Julia code was generated.")
                return None

            if self.enable_validation:
                print("Starting validation process...")
                code_context = {
                    'description': simulation_plan,
                    'required_packages': self._detect_required_packages(initial_code)
                }
                
                # Run the validation chat
                final_code = self._create_validation_chat(initial_code, code_context)
                if final_code:
                    initial_code = final_code
                    print("Code successfully validated and refined.")
                else:
                    print("Warning: Could not extract validated code, using initial version.")

            # Save the final code
            print("Saving generated code...")
            file_path = self._save_code_to_file(initial_code)
            if not file_path:
                raise RuntimeError("Failed to save Julia code to file")
            return file_path

        except Exception as e:
            print(f"Error during code generation: {str(e)}")
            raise

    def _save_code_to_file(self, code):
        """
        Save Julia code to a temporary file in the specified temp directory.
        Handles Unicode characters properly by using UTF-8 encoding.

        Args:
            code (str): The code to save.

        Returns:
            str: Path to the saved file
        """
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode='w',
                encoding='utf-8',
                suffix='.jl',
                prefix='generated_',
                dir=self.temp_dir,
                delete=False
            ) as f:
                f.write(code)
                temp_path = f.name
                print(f"Generated code saved to: {temp_path}")
                self.generated_files.add(temp_path)
                return temp_path
                
        except Exception as error:
            error_msg = f"Error saving file: {str(error)}"
            print(error_msg)
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as cleanup_error:
                    print(f"Failed to delete temporary file: {str(cleanup_error)}")
            raise RuntimeError(error_msg)

    def cleanup_temp_files(self, *files_to_keep):
        """Clean up all temporary files except those in files_to_keep"""
        if not os.path.exists(self.temp_dir):
            return

        files_to_keep = set(os.path.abspath(f) for f in files_to_keep)

        for filename in os.listdir(self.temp_dir):
            file_path = os.path.join(self.temp_dir, filename)
            try:
                if os.path.isfile(file_path) and file_path not in files_to_keep:
                    os.unlink(file_path)
                    if file_path in self.generated_files:
                        self.generated_files.remove(file_path)
            except Exception as e:
                print(f"Warning: Could not delete {file_path}: {e}")

        # Also clean up any tracked files that might have been moved
        for file_path in list(self.generated_files):
            if not os.path.exists(file_path):
                self.generated_files.remove(file_path)