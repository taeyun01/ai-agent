from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from env import FIRECRAWL_API_KEY
from firecrawl import Firecrawl


def _web_search(query: str):
    firecrawl = Firecrawl(api_key=FIRECRAWL_API_KEY)

    # query: 특정 검색어는 query로 받기로 했으니, 검색어는 query로 받음
    # limit: 최대 검색 결과 수
    # integration: 검색 결과를 어떤 형태로 반환할지 (어떤 프레임워크를 써서 반환할건지)
    response = firecrawl.search(query, limit=5, integration="crewai")
    # print(response)

    # 검색 결과가 없으면 오류 메시지 반환
    if not response:
        return f"No search results found for query: {query}"

    # 검색 결과를 저장할 리스트
    search_results = []

    if response.web:
        for result in response.web:
            title = getattr(result, "title", "No Title")
            url = getattr(result, "url", "")
            description = getattr(result, "description", "")

            search_results.append(
                {
                    "title": title,
                    "url": url,
                    "content": (
                        # 설명이 500자 이상이면 500이후 ... 반환, 아니면 전체 반환
                        description[:500] + "..."
                        if len(description) > 500
                        else description
                    ),
                }
            )
        # 에이전트한테 보낼 검색 결과 형식
        search_result = {
            "query": query,
            "results_count": len(search_results),
            "results": search_results,
        }
        return search_result


class WebSearchToolInput(BaseModel):
    """Input schema for WebSearchTool."""

    query: str = Field(..., description="The search query to look for.")


class WebSearchTool(BaseTool):
    name: str = "web_search_tool"
    description: str = (
        "Searches the web for information based on a query and returns relevant results with titles, URLs, and content snippets"
    )
    args_schema: Type[BaseModel] = WebSearchToolInput

    def _run(self, query: str):
        # Your tool's logic here
        return _web_search(query)


web_search_tool = WebSearchTool()

# print(_web_search("블랙핑크"))
