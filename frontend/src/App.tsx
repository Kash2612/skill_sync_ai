import SearchPage from "./pages/SearchPage";

export default function App() {
	return (
		<div className="min-h-screen">
			<div className="mx-auto max-w-5xl p-6">
				<header className="mb-6">
					<h1 className="text-2xl font-semibold">skill_sync_ai</h1>
					<p className="text-sm text-gray-300">Find solutions across Slack, Confluence, Jira, GitHub, and the web.</p>
				</header>
				<SearchPage />
			</div>
		</div>
	);
}


