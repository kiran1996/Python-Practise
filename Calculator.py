import sys

def isMatch(s, p):
    return s == p

# Get arguments from command line
if len(sys.argv) == 4:
    int1 = sys.argv[1]
    int2 = sys.argv[3]
    operator = sys.argv[2]
    if operator == '+':
        result = int(int1) + int(int2)
        print(f"{int1} + {int2} = {result}")
    elif operator == '*':
        result = int(int1) * int(int2)
        print(f"{int1} * {int2} = {result}")
    elif operator == '-':
        result = int(int1) - int(int2)
        print(f"{int1} - {int2} = {result}")
    elif operator == '/':
        if int(int2) != 0:
            result = int(int1) / int(int2)
            print(f"{int1} / {int2} = {result}")
        else:
            print("Error: Division by zero is not allowed.")
    else:
        print("Invalid operator. Please use '+', '-', '*', or '/'.")
else:
    print("Usage: python Calculator.py <int1> <operator> <int2>")