from verifier import run_tests


def main():
    result = run_tests(".")

    print("\n================ VERIFICATION ================\n")
    print("Success:", result["success"])
    print("Return code:", result["return_code"])

    print("\n---------------- TEST OUTPUT ----------------\n")
    print(result["stdout"])

    if result["stderr"]:
        print("\n---------------- ERRORS ----------------\n")
        print(result["stderr"])


if __name__ == "__main__":
    main()