import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_service import DataServiceError, fetch_stock_data, is_japanese_ticker, parse_tickers
from localization import PERIOD_LABELS, PERIOD_OPTIONS, TEXTS
from metrics import calculate_drawdown, calculate_metrics, normalize_to_100


st.set_page_config(page_title="米国株・日本株分析", layout="wide")

PLOTLY_CONFIG = {
    "displaylogo": False,
    "scrollZoom": False,
    "doubleClick": False,
    "modeBarButtonsToRemove": [
        "zoom",
        "pan",
        "select",
        "lasso2d",
        "zoomIn",
        "zoomOut",
        "autoScale",
        "resetScale",
    ],
}


def t(key: str) -> str:
    return TEXTS[st.session_state.lang][key]


def fmt_currency(value: float, ticker: str) -> str:
    if not np.isfinite(value):
        return t("na")
    symbol = "円" if is_japanese_ticker(ticker) else "$"
    return f"{value:,.2f} {symbol}" if symbol == "円" else f"{symbol}{value:,.2f}"


def fmt_percent(value: float, signed: bool = True) -> str:
    if not np.isfinite(value):
        return t("na")
    prefix = "+" if signed and value > 0 else ""
    return f"{prefix}{value * 100:.2f}%"


def fmt_number(value: float) -> str:
    if not np.isfinite(value):
        return t("na")
    return f"{value:.2f}"


def render_style() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; padding-bottom: 2rem; }
        .app-header { border-bottom: 1px solid #e5e7eb; padding-bottom: 1rem; margin-bottom: 1rem; }
        .app-header h1 { font-size: 2rem; margin-bottom: .4rem; letter-spacing: 0; }
        .app-header p { color: #4b5563; margin: 0; max-width: 880px; }
        .metric-card {
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 1rem;
            background: #ffffff;
            min-height: 106px;
        }
        .metric-card .label { color: #6b7280; font-size: .88rem; margin-bottom: .35rem; }
        .metric-card .value { color: #111827; font-size: 1.45rem; font-weight: 650; overflow-wrap: anywhere; }
        .examples {
            border-left: 3px solid #2563eb;
            padding-left: .9rem;
            color: #374151;
            line-height: 1.7;
        }
        footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    left, right = st.columns([4, 1])
    with left:
        st.markdown(
            f"""
            <div class="app-header">
                <h1>{t("app_title")}</h1>
                <p>{t("app_description")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        lang_label = st.selectbox(t("language"), ["日本語", "中文"], index=0 if st.session_state.lang == "ja" else 1)
        st.session_state.lang = "ja" if lang_label == "日本語" else "zh"


def render_examples() -> None:
    st.markdown(f"#### {t('examples')}")
    st.markdown(
        f"""
        <div class="examples">
        <strong>{t("japan_stocks")}</strong><br>
        7203.T: トヨタ自動車 / 6758.T: ソニーグループ / 9984.T: ソフトバンクグループ / 8306.T: 三菱UFJフィナンシャル・グループ<br>
        <strong>{t("us_stocks_etfs")}</strong><br>
        AAPL: Apple / MSFT: Microsoft / NVDA: NVIDIA / QQQM: Invesco NASDAQ 100 ETF / VOO: Vanguard S&P 500 ETF / SMH: VanEck Semiconductor ETF
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_cards(values: dict, ticker: str) -> None:
    cards = [
        (t("current_price"), fmt_currency(values["current_price"], ticker)),
        (t("total_return"), fmt_percent(values["total_return"])),
        (t("cagr"), fmt_percent(values["cagr"])),
        (t("volatility"), fmt_percent(values["volatility"], signed=False)),
        (t("max_drawdown"), fmt_percent(values["max_drawdown"], signed=False)),
        (t("sharpe"), fmt_number(values["sharpe"])),
    ]
    columns = st.columns(3)
    for i, (label, value) in enumerate(cards):
        with columns[i % 3]:
            st.markdown(
                f'<div class="metric-card"><div class="label">{label}</div><div class="value">{value}</div></div>',
                unsafe_allow_html=True,
            )


def base_layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        height=420,
        dragmode=False,
        margin=dict(l=20, r=20, t=60, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis_title=t("date"),
        yaxis_title=y_title,
        template="plotly_white",
    )
    return fig


def render_charts(stock_data) -> None:
    data = stock_data.data
    price = data["Price"]
    ma20 = price.rolling(20).mean()
    ma60 = price.rolling(60).mean()

    price_fig = go.Figure()
    price_fig.add_trace(go.Scatter(x=data.index, y=price, name=t("close"), mode="lines"))
    price_fig.add_trace(go.Scatter(x=data.index, y=ma20, name=t("ma20"), mode="lines"))
    price_fig.add_trace(go.Scatter(x=data.index, y=ma60, name=t("ma60"), mode="lines"))
    st.plotly_chart(base_layout(price_fig, t("price_chart"), t("price")), width="stretch", config=PLOTLY_CONFIG)

    volume_fig = go.Figure()
    volume_fig.add_trace(go.Bar(x=data.index, y=data["Volume"], name=t("volume"), marker_color="#64748b"))
    st.plotly_chart(base_layout(volume_fig, t("volume_chart"), t("volume")), width="stretch", config=PLOTLY_CONFIG)

    drawdown = calculate_drawdown(price)
    drawdown_fig = go.Figure()
    drawdown_fig.add_trace(go.Scatter(x=drawdown.index, y=drawdown * 100, name=t("max_drawdown"), mode="lines", fill="tozeroy"))
    st.plotly_chart(base_layout(drawdown_fig, t("drawdown_chart"), "%"), width="stretch", config=PLOTLY_CONFIG)


def build_summary(values: dict, period: str) -> str:
    drawdown = fmt_percent(values["max_drawdown"], signed=False)
    total_return = values.get("total_return", np.nan)
    volatility = values.get("volatility", np.nan)
    period_label = PERIOD_LABELS[st.session_state.lang][period]

    if not np.isfinite(total_return):
        return t("too_little_data")
    if total_return < -0.01:
        key = "negative_return"
    elif total_return > 0.01 and np.isfinite(volatility) and volatility >= 0.30:
        key = "positive_return_high_vol"
    elif total_return > 0.01:
        key = "positive_return_low_vol"
    else:
        key = "neutral_return"
    return t(key).format(period=period_label, drawdown=drawdown)


def render_single_analysis(ticker: str, period: str) -> None:
    try:
        stock_data = fetch_stock_data(ticker, period)
    except DataServiceError as exc:
        st.error(t(exc.message_key))
        return

    metrics = calculate_metrics(stock_data.data["Price"])
    render_metric_cards(metrics, stock_data.ticker)
    st.markdown(f"#### {t('summary')}")
    st.info(build_summary(metrics, period))
    render_charts(stock_data)


def render_comparison(period: str) -> None:
    st.markdown(f"### {t('comparison')}")
    default_value = st.session_state.get("comparison_tickers", "7203.T, AAPL, QQQM")
    raw_value = st.text_input(t("comparison_input"), value=default_value)
    if not st.button(t("comparison_button")) and "comparison_ready" not in st.session_state:
        st.session_state.comparison_ready = True

    try:
        tickers = parse_tickers(raw_value, limit=3)
    except DataServiceError as exc:
        st.error(t(exc.message_key))
        return

    normalized = pd.DataFrame()
    rows = []
    errors = []
    for ticker in tickers:
        try:
            stock_data = fetch_stock_data(ticker, period)
            price = stock_data.data["Price"]
            normalized[stock_data.ticker] = normalize_to_100(price)
            values = calculate_metrics(price)
            rows.append(
                {
                    t("ticker"): stock_data.ticker,
                    t("total_return"): fmt_percent(values["total_return"]),
                    t("volatility"): fmt_percent(values["volatility"], signed=False),
                    t("max_drawdown"): fmt_percent(values["max_drawdown"], signed=False),
                }
            )
        except DataServiceError as exc:
            errors.append(f"{ticker}: {t(exc.message_key)}")

    for error in errors:
        st.warning(error)

    if normalized.empty:
        st.error(t("no_data"))
        return

    fig = go.Figure()
    for column in normalized.columns:
        fig.add_trace(go.Scatter(x=normalized.index, y=normalized[column], name=column, mode="lines"))
    st.plotly_chart(base_layout(fig, t("comparison_chart"), t("normalized")), width="stretch", config=PLOTLY_CONFIG)

    if rows:
        st.markdown(f"#### {t('comparison_table')}")
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def main() -> None:
    if "lang" not in st.session_state:
        st.session_state.lang = "ja"

    render_style()
    render_header()

    with st.sidebar:
        render_examples()

    periods = PERIOD_OPTIONS[st.session_state.lang]
    default_period_label = PERIOD_LABELS[st.session_state.lang]["1y"]
    with st.container():
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            ticker = st.text_input(t("ticker"), value="7203.T", help=t("ticker_help"))
        with col2:
            period_label = st.selectbox(t("period"), list(periods.keys()), index=list(periods.keys()).index(default_period_label))
        with col3:
            st.write("")
            st.write("")
            analyze = st.button(t("analyze"), type="primary", width="stretch")

    selected_period = periods[period_label]
    if analyze or True:
        render_single_analysis(ticker, selected_period)

    st.divider()
    render_comparison(selected_period)
    st.divider()
    st.caption(t("disclaimer"))


if __name__ == "__main__":
    main()
