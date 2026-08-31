from git_tools import get_git_diff


def main():
    diff = get_git_diff(".")

    print("\n================ GIT DIFF ================\n")
    if diff:
        print(diff)
    else:
        print("No changes detected.")


if __name__ == "__main__":
    main()