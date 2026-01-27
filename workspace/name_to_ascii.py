"""
Name to ASCII Converter

A simple program that takes a name as input and displays the ASCII values
of each character.
"""

def name_to_ascii(name):
    """
    Convert each character in a name to its ASCII value.
    
    Args:
        name (str): The name to convert
        
    Returns:
        list: List of ASCII values for each character
    """
    return [ord(char) for char in name]


def display_ascii(name):
    """
    Display the ASCII conversion in a formatted way.
    
    Args:
        name (str): The name to convert and display
    """
    print(f"\nName: {name}")
    print("-" * 50)
    print(f"{'Character':<15} {'ASCII Value':<15}")
    print("-" * 50)
    
    for char in name:
        ascii_val = ord(char)
        print(f"{repr(char):<15} {ascii_val:<15}")
    
    print("-" * 50)
    ascii_values = name_to_ascii(name)
    print(f"ASCII Values: {ascii_values}")
    print(f"As string: {' '.join(map(str, ascii_values))}")


if __name__ == "__main__":
    print("=" * 50)
    print("        NAME TO ASCII CONVERTER")
    print("=" * 50)
    
    # Get name from user
    name = input("\nEnter a name: ")
    
    # Display ASCII conversion
    display_ascii(name)
    
    print("\n" + "=" * 50)
