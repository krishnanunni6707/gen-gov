import argparse
import runpy
import importlib
import retrieval_pipeline


def run_injection():
    # injection_pipeline.py performs indexing at import/run; execute it on demand
    runpy.run_path("injection_pipeline.py", run_name="__main__")


def run_scraper(max_pages=None):
    try:
        import scraper as scraper_mod
        args = [str(max_pages)] if max_pages is not None else []
        return scraper_mod.main(args)
    except Exception as e:
        print(f"Failed to run scraper: {e}")
        return 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="GovHelp: retrieve answers from local index")
    parser.add_argument("--inject", action="store_true", help="Rebuild the local Chroma index by running injection_pipeline")
    parser.add_argument("--scrape", action="store_true", help="Run the site scraper before injection")
    parser.add_argument("--max-pages", type=int, default=200, help="Max pages per site for the scraper")
    parser.add_argument("--k", type=int, default=5, help="Number of documents to retrieve")
    parser.add_argument("--query", type=str, help="Question to ask the assistant (skip interactive prompt)")
    args = parser.parse_args(argv)

    if args.scrape:
        print("Running scraper...")
        run_scraper(max_pages=args.max_pages)

    if args.inject:
        print("Running injection pipeline to (re)build index...")
        run_injection()

    # Prompt the user for the query interactively. If --query was provided,
    # ask the user to confirm or edit it.
    user_query = args.query
    try:
        if user_query:
            prompt = input(f"\nQuestion [{user_query}]: (press Enter to use, or type a new question) ")
            if prompt and prompt.strip():
                user_query = prompt.strip()
        else:
            user_query = input("\nEnter your question: ")
    except KeyboardInterrupt:
        print("\nAborted.")
        return 1

    print(f"\nSearching for information related to: '{user_query}'...")
    docs = retrieval_pipeline.retrieve_context(user_query, k=args.k)

    if not docs:
        print("No relevant documents found in the local database.")
        return 1

    answer = retrieval_pipeline.generate_answer(user_query, docs)
    if answer:
        print("\n\n--- Final Answer ---\n")
        print(answer)

    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))