import arxiv
import json
import os
import sys
from pathlib import Path
from typing import List
from fastmcp import FastMCP

PAPER_DIR = "papers"

MAX_RESULTS_LIMIT = 25
MAX_TOPIC_LENGTH = 64

mcp = FastMCP("research")

def resolve_topic_dir(topic: str) -> Path:
    """
    Build the directory for a topic, refusing anything outside PAPER_DIR.
    """
    base_dir = Path(PAPER_DIR).resolve()
    topic_dir = (base_dir / topic.lower().replace(" ", "_")).resolve()

    if topic_dir == base_dir or not topic_dir.is_relative_to(base_dir):
        raise ValueError(f"Invalid topic: '{topic}' must resolve to a subdirectory of {base_dir}")

    return topic_dir

@mcp.tool()
def search_papers(topic: str, max_results: int = 5) -> List[str]:
    """
    Search for papers on arXiv based on a topic and store their information.

    Args:
        topic: The topic to search for
        max_results: Maximum number of results to retrieve (default: 5)

    Raises:
        ValueError: If the topic is empty, too long or resolves outside the papers directory,
                    or if max_results is not between 1 and MAX_RESULTS_LIMIT

    Returns:
        List of paper IDs found in the search
    """
    if not 1 <= max_results <= MAX_RESULTS_LIMIT:
        raise ValueError(f"max_results must be between 1 and {MAX_RESULTS_LIMIT}")

    if len(topic) > MAX_TOPIC_LENGTH:
        raise ValueError(f"topic must have at most {MAX_TOPIC_LENGTH} characters")

    if not topic.strip():
        raise ValueError("topic must not be empty or whitespace only")

    client = arxiv.Client()

    search = arxiv.Search(
        query = topic,
        max_results = max_results,
        sort_by = arxiv.SortCriterion.Relevance
    )

    papers = client.results(search)
    
    path = resolve_topic_dir(topic)
    path.mkdir(parents=True, exist_ok=True)
    
    file_path = path / "papers_info.json"

    try:
        with open(file_path, "r") as json_file:
            papers_info = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError):
        papers_info = {}

    paper_ids = []
    for paper in papers:
        paper_ids.append(paper.get_short_id())
        paper_info = {
            'title': paper.title,
            'authors': [author.name for author in paper.authors],
            'summary': paper.summary,
            'pdf_url': paper.pdf_url,
            'published': str(paper.published.date())
        }
        papers_info[paper.get_short_id()] = paper_info
    
    with open(file_path, "w") as json_file:
        json.dump(papers_info, json_file, indent=2)
    
    print(f"Results are saved in: {file_path}", file=sys.stderr)
    
    return paper_ids

@mcp.tool()
def extract_info(paper_id: str) -> str:
    """
    Search for information about a specific paper across all topic directories.
    
    Args:
        paper_id: The ID of the paper to look for
        
    Returns:
        JSON string with paper information if found, error message if not found
    """
    if not os.path.isdir(PAPER_DIR):
        return f"There's no saved information related to paper {paper_id}."

    for item in os.listdir(PAPER_DIR):
        item_path = os.path.join(PAPER_DIR, item)
        if os.path.isdir(item_path):
            file_path = os.path.join(item_path, "papers_info.json")
            if os.path.isfile(file_path):
                try:
                    with open(file_path, "r") as json_file:
                        papers_info = json.load(json_file)
                        if paper_id in papers_info:
                            return json.dumps(papers_info[paper_id], indent=2)
                except (FileNotFoundError, json.JSONDecodeError) as e:
                    print(f"Error reading {file_path}: {str(e)}", file=sys.stderr)
                    continue
    
    return f"There's no saved information related to paper {paper_id}."

def main():
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
