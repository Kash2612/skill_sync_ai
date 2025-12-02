export default function LoadingSkeleton() {
	return (
		<div className="card animate-pulse">
			<div className="mb-2 h-5 w-1/4 rounded bg-gray-700" />
			<div className="h-4 w-full rounded bg-gray-800" />
			<div className="mt-2 h-4 w-3/4 rounded bg-gray-800" />
		</div>
	);
}


