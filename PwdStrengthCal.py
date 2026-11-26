import math
import string
import hashlib
from zxcvbn import zxcvbn # type: ignore

HAS_ZXCVBN = True

# who even cares about performance, as long as it goes from A to B? 
# besides i dont care about performance when using python
# Also, its not like you need it to be 0.001 ms faster. you would rarely need it daily
# but i assure you your password is going nowhere

def raw_pool_size(password: str) -> int:
    pool = 0
    if any(c in string.ascii_lowercase for c in password):
        pool += 26
    if any(c in string.ascii_uppercase for c in password):
        pool += 26
    if any(c in string.digits for c in password):
        pool += 10
    if any(c in string.punctuation for c in password):
        pool += len(string.punctuation)
    return pool


def format_large_int(n: int) -> str:
    if n < 10**12:
        return f"{n:,}"
    exponent = len(str(n)) - 1
    mantissa = n / (10**exponent)
    return f"{mantissa:.3f}e+{exponent} ({n:,})"


def format_seconds(seconds: float) -> str:
    if seconds < 1:
        return "less than 1 second"
    minute = 60
    hour = 3600
    day = 86400
    year = day * 365.25

    if seconds < minute:
        return f"{seconds:.2f} seconds"
    if seconds < hour:
        return f"{seconds / minute:.2f} minutes"
    if seconds < day:
        return f"{seconds / hour:.2f} hours"
    if seconds < year:
        return f"{seconds / day:.2f} days"

    years = seconds / year
    if years < 1e9:
        return f"{years:,.2f} years"
    return f"{years:.2e} years"


def analyze_password(password: str, custom_rate: float = 1e10) -> None:
    if not password:
        print("Empty input—nothing to evaluate.")
        return

    length = len(password)
    pool = raw_pool_size(password)
    raw_combinations = (pool ** length) if pool > 0 else 0
    raw_bits = (length * math.log2(pool)) if pool > 0 else 0.0

    print("\n--- Strength & Scale Report ---")
    print(f"Length: {length} characters")
    print(f"Character pool size (detected sets): {pool}")
    print(f"Nominal pool entropy: {raw_bits:.2f} bits")
    print(f"Raw combinatorial space (pool^length): {format_large_int(raw_combinations)}")

    if HAS_ZXCVBN:
        res = zxcvbn(password)
        pattern_guesses = int(round(res["guesses"]))
        pattern_bits = math.log2(pattern_guesses) if pattern_guesses > 0 else 0.0
        custom_seconds = pattern_guesses / custom_rate if custom_rate > 0 else float("inf")

        print(f"zxcvbn score: {res['score']}/4")
        print(f"Pattern-adjusted guesses: {format_large_int(pattern_guesses)}")
        print(f"Effective pattern entropy: {pattern_bits:.2f} bits")
        print(f"Throttled offline crack time (1e4/s): {res['crack_times_display']['offline_slow_hashing_1e4_per_second']}")
        print(f"Custom rate ({custom_rate:.1e}/s) est. time: {format_seconds(custom_seconds)}")

        warning = res["feedback"]["warning"]
        suggestions = res["feedback"]["suggestions"]
        if warning:
            print(f"Pattern warning: {warning}")
        if suggestions:
            print("Suggestions:")
            for tip in suggestions:
                print(f"  - {tip}")
    else:
        print("zxcvbn not installed—showing raw pool math only (install with: pip install zxcvbn).")


if __name__ == "__main__":
    # Uses standard input() so typed characters echo on screen as requested.
    pwd = input("Enter a password or passphrase to evaluate: ")
    rate_input = input("Custom guesses/sec (press Enter for 1e10): ").strip()
    print(f"Your password hash:\n{hashlib.sha256(pwd.encode()).hexdigest()}\n")

    try:
        rate = float(rate_input) if rate_input else 1e10
        if rate <= 0:
            rate = 1e10
    except ValueError:
        rate = 1e10

    analyze_password(pwd, custom_rate=rate)
    input("\n Press Enter to exit...")
