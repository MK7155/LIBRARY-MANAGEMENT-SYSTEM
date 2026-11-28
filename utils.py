"""Small reusable command-line presentation helpers."""


def print_heading(title):
    """Print a consistently formatted section heading."""
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def pause():
    """Wait for the user before redisplaying the menu."""
    input("\nPress Enter to continue...")
