import random


def play_guessing_game(secret: int | None = None, simulated_guesses: list[int] | None = None) -> int:
    target = secret if secret is not None else random.randint(1, 20)
    attempts = 0
    guess_iter = iter(simulated_guesses) if simulated_guesses is not None else None

    while True:
        attempts += 1
        if guess_iter is not None:
            guess = next(guess_iter)
        else:
            guess = int(input("Guess a number (1-20): "))

        if guess < target:
            print(f"Attempt {attempts}: {guess} -> Too low")
        elif guess > target:
            print(f"Attempt {attempts}: {guess} -> Too high")
        else:
            print(f"Attempt {attempts}: {guess} -> Correct in {attempts} attempts!")
            return attempts


if __name__ == "__main__":
    play_guessing_game(secret=14, simulated_guesses=[8, 17, 14])
