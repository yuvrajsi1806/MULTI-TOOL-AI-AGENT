
from agent import run_agent


def main():
    print("\n====================================")
    print("       MULTI-TOOL AI AGENT")
    print("====================================")
    print("Available tools:")
    print("1. Calculator")
    print("2. Web Search")
    print("3. File Reader")
    print("\nType 'exit' to quit.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Agent: Goodbye!")
            break

        if not question:
            print("Agent: Please enter a question.")
            continue

        print("\nAgent: Thinking...")

        answer = run_agent(question)

        print("\nAgent:", answer)


if __name__ == "__main__":
    main()
