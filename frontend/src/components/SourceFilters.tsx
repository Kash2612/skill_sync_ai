type Source = "slack" | "confluence" | "jira" | "github" | "web";

type Props = {
  value: Source[];
  onChange: (v: Source[]) => void;
};

const ALL: Source[] = ["slack", "confluence", "jira", "github", "web"];

export default function SourceFilters({ value, onChange }: Props) {
  const toggle = (s: Source) => {
    if (value.includes(s)) onChange(value.filter((x) => x !== s));
    else onChange([...value, s]);
  };
  return (
    <div className="flex flex-wrap items-center gap-3 text-sm">
      <span className="text-gray-300">Sources:</span>
      {ALL.map((s) => (
        <label key={s} className="inline-flex items-center gap-2">
          <input
            type="checkbox"
            className="h-4 w-4 accent-indigo-600"
            checked={value.includes(s)}
            onChange={() => toggle(s)}
          />
          <span className="capitalize">{s}</span>
        </label>
      ))}
    </div>
  );
}


