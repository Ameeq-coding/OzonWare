from oletools.olevba import VBA_Parser, VBA_Scanner
import os

def scanofficefile(file_path):
    try:
        # Create a VBA_Parser instance and parse the macros
        vba_parser = VBA_Parser(file_path)
        vba_modules = vba_parser.extract_macros()

        # Check if any VBA macros are found
        if vba_modules:
            for module in vba_modules:
                # Analyze the macros for potentially malicious patterns
                vba_scanner = VBA_Scanner(module.code)
                vba_scanner.scan()

                if vba_scanner.has_vba_keywords:
                    return True

        return False

    except FileNotFoundError:
        print("File not found. Please provide a valid file path.")
        return False

   
