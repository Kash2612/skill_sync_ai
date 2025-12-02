import { JiraItem } from "../../types";

type Props = { items: JiraItem[] };

export default function JiraSection({ items }: Props) {
  return (
    <section className="card">
      <h2 className="mb-2 text-lg font-semibold">Jira</h2>
      {items.length === 0 ? (
        <p className="text-sm text-gray-300">No related tickets.</p>
      ) : (
        <ul className="space-y-2">
          {items.map((it) => (
            <li key={it.url} className="rounded-md border border-gray-700 p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <a href={it.url} target="_blank" rel="noreferrer" className="font-medium underline">
                    {it.key}: {it.title}
                  </a>
                </div>
                <div className="text-xs text-gray-300">
                  {it.status && <span className="mr-2 rounded bg-gray-700 px-2 py-0.5">{it.status}</span>}
                  {it.assignee && <span className="mr-2">Assignee: {it.assignee}</span>}
                  {it.updatedAt && <span>Updated: {it.updatedAt}</span>}
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}


