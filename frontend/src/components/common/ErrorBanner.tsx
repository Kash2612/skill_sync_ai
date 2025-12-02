type Props = { message: string };

export default function ErrorBanner({ message }: Props) {
	return (
		<div className="rounded-md border border-red-800 bg-red-900/30 p-3 text-sm text-red-200">
			{message}
		</div>
	);
}


