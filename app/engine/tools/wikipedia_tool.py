from app.engine.tools.base import BaseTool


class WikipediaTool(BaseTool):
    name = "wikipedia"
    description = "Look up a Wikipedia article. Input: article topic/title"

    def execute(self, input_str: str) -> str:
        import wikipedia

        # Clean input: take only the first line to strip any trailing model artifacts
        query = input_str.strip().split("\n")[0].strip()

        try:
            # Disable auto_suggest to prevent wrong redirects (e.g. "Paris" -> "Perić")
            page = wikipedia.page(query, auto_suggest=False)
            return page.summary[:1000]
        except wikipedia.exceptions.PageError:
            # Fallback: search for the term and use the first result
            try:
                search_results = wikipedia.search(query, results=3)
                if search_results:
                    page = wikipedia.page(search_results[0], auto_suggest=False)
                    return page.summary[:1000]
                return f"No Wikipedia page found for '{query}'"
            except wikipedia.exceptions.DisambiguationError as de:
                return f"Disambiguation: {', '.join(de.options[:5])}"
            except Exception:
                return f"No Wikipedia page found for '{input_str}'"
        except wikipedia.exceptions.DisambiguationError as e:
            return f"Disambiguation: {', '.join(e.options[:5])}"
        except Exception as e:
            return f"Wikipedia error: {e}"
