import { Solution } from "../../types";

type Props = { solution: Solution };

export default function SolutionSection({ solution }: Props) {
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(solution.text || "");
    } catch {
      // ignore
    }
  };
  return (
    <section className="card">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Solution</h2>
        <button
          className="rounded-md border border-gray-600 px-3 py-1 text-xs hover:bg-gray-800"
          onClick={copy}
        >
          Copy
        </button>
      </div>
      <p className="whitespace-pre-wrap text-gray-100">{solution.text}</p>
    </section>
  );
}


