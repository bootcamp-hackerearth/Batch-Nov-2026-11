# 1. Multiplication table (nested loop)
for i in range(1, 6):
    for j in range(1, 6):
        print(f"{i}x{j}={i*j}", end="  ")
    print()

# 2. Number guessing game
secret = 7
guesses = [3, 9, 7]
tries = 0
for g in guesses:
    tries += 1
    if g < secret:
        print(f"Try {tries}: {g} -> Low")
    elif g > secret:
        print(f"Try {tries}: {g} -> High")
    else:
        print(f"Try {tries}: {g} -> Correct in {tries} tries!")
        break

# 3. Simple string helpers
word = "  madam  "
clean = word.strip().lower()
print("Palindrome:", clean == clean[::-1])
print("Word count:", len("hello python world".split()))
print("Title case:", "hello python world".title())

# 4. Simple price table
items = [("Pen", 10, 2), ("Book", 50, 1)]
print(f"{'Item':<10} {'Qty':<5} {'Total'}")
for name, price, qty in items:
    print(f"{name:<10} {qty:<5} {price * qty}")