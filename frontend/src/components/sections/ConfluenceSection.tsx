import { ConfluenceItem } from "../../types";

type Props = { items: ConfluenceItem[] };

export default function ConfluenceSection({ items }: Props) {
  return (
    <section className="card">
      <h2 className="mb-2 text-lg font-semibold">Confluence</h2>
      {items.length === 0 ? (
        <p className="text-sm text-gray-300">No matching pages.</p>
      ) : (
        <ul className="space-y-2">
          {items.map((it) => (
            <li key={it.url} className="rounded-md border border-gray-700 p-3">
              <div className="flex items-center justify-between">
                <a href={it.url} target="_blank" rel="noreferrer" className="font-medium underline">
                  {it.title}
                </a>
                {it.updatedAt && <span className="text-xs text-gray-400">{it.updatedAt}</span>}
              </div>
              {it.snippet && <p className="mt-1 text-sm text-gray-200">{it.snippet}</p>}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}


