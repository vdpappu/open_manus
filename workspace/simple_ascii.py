# Simple Name to ASCII Converter

name = input("Enter a name: ")

print(f"\nName: {name}")
print("ASCII values:", [ord(char) for char in name])

# Show each character with its ASCII value
for char in name:
    print(f"{char} -> {ord(char)}")
