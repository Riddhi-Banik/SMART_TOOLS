import hashlib

# Hash a string (must be encoded to bytes first)
hashed = "Insert your hashed password here"
print("Welcome to pwd hash checker!\nHere, you check is correctly memorized or not.\n")
if __name__ == "__main__":
    while True:
        if hashed == hashlib.sha256(input("Enter your password: ").encode()).hexdigest():
            print("Password is correct!")
            break
        else:
            print("Password is incorrect.")
    print("Thank you for using pwd hash checker!")
    input("Press enter to exit...") 
