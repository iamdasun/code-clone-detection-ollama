import subprocess
import os
import sys
import tempfile
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class DynamicValidator:
    def __init__(self):
        # Use RAM disk for faster I/O if available
        self.temp_base = "/dev/shm" if os.path.exists("/dev/shm") else None

    def validate(self, code, language, test_cases):
        """
        Compiles and runs the code against all test cases.
        Returns (success: bool, error_message: str)
        """
        with tempfile.TemporaryDirectory(dir=self.temp_base) as temp_dir:
            # Save code to file
            filename = "Main.java" if language == "Java" else "solution" + self._get_extension(language)
            filepath = os.path.join(temp_dir, filename)
            
            with open(filepath, 'w') as f:
                f.write(code)

            # Compile
            compile_cmd = self._get_compile_cmd(language, filepath, temp_dir)
            if compile_cmd:
                try:
                    subprocess.run(
                        compile_cmd, 
                        shell=True, 
                        check=True, 
                        capture_output=True, 
                        timeout=config.COMPILER_TIMEOUT_SECONDS
                    )
                except subprocess.CalledProcessError as e:
                    return False, f"Compilation Error:\n{e.stderr.decode()}"
                except subprocess.TimeoutExpired:
                    return False, "Compilation Timeout"

            # Execute
            run_cmd = self._get_run_cmd(language, filepath, temp_dir)
            
            for i, test_case in enumerate(test_cases):
                input_data = test_case.get('input', '')
                expected_output = test_case.get('output', '').strip()
                
                try:
                    result = subprocess.run(
                        run_cmd,
                        input=input_data.encode(),
                        capture_output=True,
                        shell=True,
                        timeout=config.TIMEOUT_SECONDS
                    )
                    
                    actual_output = result.stdout.decode().strip()
                    if result.returncode != 0:
                        return False, f"Runtime Error (Test Case {i}):\n{result.stderr.decode()}"
                    
                    if actual_output != expected_output:
                        # Truncate long discrepancies
                        msg = f"Output Mismatch (Test Case {i}):\nExpected: {expected_output[:50]}...\nActual: {actual_output[:50]}..."
                        return False, msg
                        
                except subprocess.TimeoutExpired:
                    return False, f"Execution Timeout (Test Case {i})"

        return True, None

    def _get_extension(self, language):
        if language == "C": return ".c"
        if language == "C++": return ".cpp"
        if language == "Python": return ".py"
        return ".java" # Default

    def _get_compile_cmd(self, language, filepath, temp_dir):
        if language == "Java":
            return config.COMMANDS["Java"]["compile"].format(src=filepath)
        elif language == "C":
            exe = os.path.join(temp_dir, "a.out")
            return config.COMMANDS["C"]["compile"].format(src=filepath, exe=exe)
        elif language == "C++":
            exe = os.path.join(temp_dir, "a.out")
            return config.COMMANDS["C++"]["compile"].format(src=filepath, exe=exe)
        return None

    def _get_run_cmd(self, language, filepath, temp_dir):
        if language == "Java":
            # Classpath must include temp_dir
            return config.COMMANDS["Java"]["run"].format(cp=temp_dir)
        elif language == "C" or language == "C++":
            exe = os.path.join(temp_dir, "a.out")
            return config.COMMANDS[language]["run"].format(exe=exe)
        elif language == "Python":
            return config.COMMANDS["Python"]["run"].format(src=filepath)
        return ""
