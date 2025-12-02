import { Expert } from "../../types";

type Props = { experts: Expert[] };

export default function ExpertsSection({ experts }: Props) {
  return (
    <section className="card">
      <h2 className="mb-2 text-lg font-semibold">Top Experts</h2>
      {experts.length === 0 ? (
        <p className="text-sm text-gray-300">No candidates identified.</p>
      ) : (
        <div className="grid gap-3 md:grid-cols-3">
          {experts.map((e) => (
            <div key={e.name + (e.handle || e.email || "")} className="rounded-md border border-gray-700 p-3">
              <div className="font-medium">{e.name}</div>
              <div className="text-xs text-gray-400">
                {e.handle && <span className="mr-2">{e.handle}</span>}
                {e.email && <span>{e.email}</span>}
              </div>
              <p className="mt-2 text-sm text-gray-200">{e.reason}</p>
              <div className="mt-3">
                <div className="h-2 w-full rounded bg-gray-800">
                  <div
                    className="h-2 rounded bg-green-500"
                    style={{ width: `${Math.round(e.confidence * 100)}%` }}
                  />
                </div>
                <div className="mt-1 text-right text-xs text-gray-400">
                  {Math.round(e.confidence * 100)}%
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}


