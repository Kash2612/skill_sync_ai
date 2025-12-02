import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { searchProblems } from "../lib/api";
import { SearchRequest, SearchResult } from "../types";
import SearchBar from "../components/SearchBar";
import SourceFilters from "../components/SourceFilters";
import LoadingSkeleton from "../components/common/LoadingSkeleton";
import ErrorBanner from "../components/common/ErrorBanner";
import SolutionSection from "../components/sections/SolutionSection";
import ConfluenceSection from "../components/sections/ConfluenceSection";
import JiraSection from "../components/sections/JiraSection";
import ExpertsSection from "../components/sections/ExpertsSection";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [sources, setSources] = useState<Array<"slack" | "confluence" | "jira" | "github" | "web">>([
    "confluence",
    "jira",
    "github",
    "slack",
    "web",
  ]);

  const { mutate, data, isPending, isError, error } = useMutation<SearchResult, Error, SearchRequest>({
    mutationKey: ["search"],
    mutationFn: async (body) => await searchProblems(body),
  });

  return (
    <div className="space-y-4">
      <div className="card">
        <SearchBar
          value={query}
          onChange={setQuery}
          onSubmit={(text) =>
            mutate({
              query: text,
              filters: { sources },
            })
          }
          isLoading={isPending}
        />
        <div className="mt-3">
          <SourceFilters value={sources} onChange={setSources} />
        </div>
      </div>

      {isPending && <LoadingSkeleton />}
      {isError && <ErrorBanner message={error?.message || "Something went wrong"} />}

      {data && !isPending && !isError && (
        <div className="grid grid-cols-1 gap-4">
          <SolutionSection solution={data.solution} />
          <ConfluenceSection items={data.confluence} />
          <JiraSection items={data.jira} />
          <ExpertsSection experts={data.experts} />
        </div>
      )}
    </div>
  );
}


