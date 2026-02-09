export type ScreenResult = {
  symbol: string;
  close: number;
  sma50: number;
  avg_volume50: number;
  liquidity_ok: boolean;
  trend_ok: boolean;
  passed: boolean;
};

export type SignalResult = {
  symbol: string;
  has_riser: boolean;
  has_tread: boolean;
  setup_ready: boolean;
  rise_percent: number | null;
  peak_price: number | null;
  breakout_level: number | null;
  breakout_triggered: boolean;
  consolidation_days: number | null;
  retracement: number | null;
  entry_index: number | null;
  entry_date: string | null;
};

export type TradeResult = {
  symbol: string;
  status: string;
  equity: number;
  risk_amount: number;
  entry_date: string | null;
  entry_price: number;
  stop_price: number;
  shares: number;
  risk_per_share: number;
  atr14: number;
  trailing_sma10: number | null;
  exit_price: number | null;
  exit_date: string | null;
  exit_reason: string | null;
  pnl_dollars: number | null;
  pnl_percent: number | null;
};

export type PipelineResult = {
  as_of: string;
  source: string;
  symbols: string[];
  screened: ScreenResult[];
  signals: SignalResult[];
  trades: TradeResult[];
};
