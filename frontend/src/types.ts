export type SearchFilters = {
  sources?: Array<"slack" | "confluence" | "jira" | "github" | "web">;
};

export type SearchRequest = {
  query: string;
  filters?: SearchFilters;
};

export type Solution = { text: string };

export type ConfluenceItem = {
  title: string;
  url: string;
  snippet?: string;
  updatedAt?: string;
};

export type JiraItem = {
  key: string;
  title: string;
  status?: string;
  assignee?: string;
  url: string;
  updatedAt?: string;
};

export type Expert = {
  name: string;
  handle?: string;
  email?: string;
  reason: string;
  confidence: number;
};

export type Citation = {
  source: string;
  url?: string;
  meta?: Record<string, unknown>;
};

export type DebugInfo = {
  timingsMs?: Record<string, number>;
  usedSources: string[];
};

export type SearchResult = {
  solution: Solution;
  confluence: ConfluenceItem[];
  jira: JiraItem[];
  experts: Expert[];
  citations: Citation[];
  debug?: DebugInfo;
};


