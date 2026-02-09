import type { PipelineResult } from "@/lib/types";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, Tbody, Td, Th, Thead, Tr } from "@/components/ui/table";
import { RuleBadges } from "@/components/rule-badges";

function money(value: number) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(value);
}

function pct(value: number) {
  return `${value.toFixed(1)}%`;
}

export function ScanDashboard({ data }: { data: PipelineResult }) {
  const setupSignals = data.signals.filter((signal) => signal.setup_ready);
  const triggeredSignals = setupSignals.filter((signal) => signal.breakout_triggered);
  const pendingTrades = data.trades.filter((trade) => trade.status === "PENDING");
  const openTrades = data.trades.filter((trade) => trade.status === "OPEN");
  const activeTrades = pendingTrades.length + openTrades.length;

  return (
    <main className="mx-auto w-full max-w-6xl px-6 pb-14 pt-10 sm:px-10">
      <section className="mb-8 flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="mb-1 text-xs uppercase tracking-[0.18em] text-muted">Momentum Breakout</p>
          <h1 className="text-4xl font-semibold leading-tight text-ink">Python Engine Dashboard</h1>
        </div>
        <div className="rounded-full border border-border bg-white px-4 py-2 text-xs text-muted shadow-soft">
          As of {data.as_of}
        </div>
      </section>

      <section className="mb-6 grid gap-4 sm:grid-cols-3">
        <Card>
          <p className="text-xs uppercase tracking-wide text-muted">Screened</p>
          <p className="mt-2 text-3xl font-semibold text-ink">{data.screened.length}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-wide text-muted">Setups</p>
          <p className="mt-2 text-3xl font-semibold text-ink">{setupSignals.length}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-wide text-muted">BUY Triggers</p>
          <p className="mt-2 text-3xl font-semibold text-ink">{triggeredSignals.length}</p>
        </Card>
      </section>

      <section className="mb-6">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-ink">Screener</h2>
            <Badge tone="neutral">{data.source}</Badge>
          </div>
          <RuleBadges
            rules={[
              "Price >= $3.00",
              "Avg Volume(50) >= 300,000",
              "Close > SMA(50)",
            ]}
          />
          <Table>
            <Thead>
              <Tr>
                <Th>Symbol</Th>
                <Th>Close</Th>
                <Th>SMA50</Th>
                <Th>Avg Vol 50</Th>
                <Th>Status</Th>
              </Tr>
            </Thead>
            <Tbody>
              {data.screened.map((row) => (
                <Tr key={row.symbol}>
                  <Td className="font-medium">{row.symbol}</Td>
                  <Td>{money(row.close)}</Td>
                  <Td>{money(row.sma50)}</Td>
                  <Td>{row.avg_volume50.toLocaleString(undefined, { maximumFractionDigits: 0 })}</Td>
                  <Td>{row.passed ? <Badge tone="good">Pass</Badge> : <Badge tone="warn">Fail</Badge>}</Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        </Card>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-lg font-semibold text-ink">Signals</h2>
          <RuleBadges
            rules={[
              "Riser: >= 30% over 63 days",
              "Tread: 4-40 days",
              "Retracement < 25%",
              "BUY trigger: close > consolidation high",
            ]}
          />
          <div className="space-y-3">
            {setupSignals.length === 0 ? (
              <p className="text-sm text-muted">No valid Riser + Tread setups detected.</p>
            ) : (
              setupSignals.map((signal) => (
                <div key={signal.symbol} className="rounded-xl border border-border p-4">
                  <div className="mb-2 flex items-center justify-between">
                    <p className="font-medium text-ink">{signal.symbol}</p>
                    {signal.breakout_triggered ? <Badge tone="good">BUY Triggered</Badge> : <Badge tone="neutral">Setup Ready</Badge>}
                  </div>
                  <p className="text-sm text-muted">
                    Riser: {signal.rise_percent !== null ? pct(signal.rise_percent * 100) : "n/a"} | Tread: {signal.consolidation_days ?? "n/a"} days
                  </p>
                  <p className="text-sm text-muted">
                    Retracement: {signal.retracement !== null ? pct(signal.retracement * 100) : "n/a"} | Breakout level:{" "}
                    {signal.breakout_level !== null ? money(signal.breakout_level) : "n/a"}
                  </p>
                </div>
              ))
            )}
          </div>
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-ink">Executor</h2>
            <Badge tone="neutral">{activeTrades} active</Badge>
          </div>
          <RuleBadges
            rules={[
              "Fixed risk: 2% of $100k",
              "Stop: LOD, capped at 1x ATR(14)",
              "Exit: close below SMA(10)",
            ]}
          />
          <div className="space-y-3">
            {data.trades.length === 0 ? (
              <p className="text-sm text-muted">No trades produced from the latest signal scan.</p>
            ) : (
              data.trades.map((trade) => (
                <div key={trade.symbol} className="rounded-xl border border-border p-4">
                  <div className="mb-2 flex items-center justify-between">
                    <p className="font-medium text-ink">{trade.symbol}</p>
                    <Badge tone={trade.status === "OPEN" ? "good" : trade.status === "PENDING" ? "warn" : "neutral"}>
                      {trade.status}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted">
                    Entry {money(trade.entry_price)} ({trade.entry_date ?? "pending trigger"}) | Stop {money(trade.stop_price)} | Shares {trade.shares}
                  </p>
                  <p className="text-sm text-muted">
                    Risk {money(trade.risk_amount)} | ATR14 {trade.atr14.toFixed(2)} | SMA10{" "}
                    {trade.trailing_sma10 !== null ? money(trade.trailing_sma10) : "n/a"}
                  </p>
                  <p className="text-sm text-muted">
                    PnL: {trade.pnl_dollars !== null ? money(trade.pnl_dollars) : "n/a"} ({trade.pnl_percent !== null ? pct(trade.pnl_percent) : "n/a"})
                    {trade.exit_date ? ` | Exit ${trade.exit_date}` : ""}
                  </p>
                </div>
              ))
            )}
          </div>
        </Card>
      </section>
    </main>
  );
}
