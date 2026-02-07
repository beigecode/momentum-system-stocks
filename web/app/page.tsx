import { ScanDashboard } from "@/components/scan-dashboard";
import { fetchScan } from "@/lib/api";

export default async function HomePage() {
  try {
    const data = await fetchScan();
    return <ScanDashboard data={data} />;
  } catch (error) {
    return (
      <main className="mx-auto flex min-h-screen w-full max-w-3xl items-center justify-center px-6">
        <div className="rounded-2xl border border-border bg-white p-8 shadow-soft">
          <p className="mb-2 text-sm uppercase tracking-[0.18em] text-muted">Scan Failed</p>
          <h1 className="mb-3 text-2xl font-semibold text-ink">Could not load scan results</h1>
          <p className="text-sm text-muted">
            Ensure the Python API is running at <code>{process.env.PYTHON_API_URL ?? "http://localhost:8000"}</code> and
            that a real data source is reachable.
          </p>
          <p className="mt-3 text-xs text-muted">{String(error)}</p>
        </div>
      </main>
    );
  }
}
