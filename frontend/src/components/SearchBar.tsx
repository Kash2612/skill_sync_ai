import { useCallback, useState, useEffect } from "react";

type Props = {
  value: string;
  onChange: (v: string) => void;
  onSubmit: (text: string) => void;
  isLoading?: boolean;
};

export default function SearchBar({ value, onChange, onSubmit, isLoading }: Props) {
  const [local, setLocal] = useState(value);

  useEffect(() => {
    setLocal(value);
  }, [value]);

  const handleSubmit = useCallback(() => {
    const text = local.trim();
    onChange(text);
    if (text) onSubmit(text);
  }, [local, onChange, onSubmit]);

  return (
    <div className="flex gap-2">
      <input
        className="flex-1 rounded-md border border-gray-700 bg-transparent px-3 py-2 outline-none focus:ring-2 focus:ring-indigo-500"
        placeholder="Describe your problem or requirement..."
        value={local}
        onChange={(e) => setLocal(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter") handleSubmit();
        }}
      />
      <button
        className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium hover:bg-indigo-500 disabled:opacity-60"
        onClick={handleSubmit}
        disabled={isLoading}
      >
        {isLoading ? "Searching..." : "Search"}
      </button>
    </div>
  );
}


