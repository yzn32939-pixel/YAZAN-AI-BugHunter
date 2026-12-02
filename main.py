from scanner import scan, save_report
from rich.console import Console

console = Console()

console.print("[bold cyan]YAZAN AI BUG HUNTER[/bold cyan]")

while True:
    print("\n1. Website Security Scan")
    print("2. Exit")

    choice = input("\nChoose an option: ")

    if choice == "1":
        url = input("Enter website URL: ")

        print("\nStarting scan...")

        result = scan(url)

        if result:
            save_report(result)

    elif choice == "2":
        print("Goodbye!")
        break

    else:
        print("Invalid option!")

