
import plotly.express as px


def team_bar_chart(data, metric, title, ascending=False):

    chart_data = data.sort_values(
        metric,
        ascending=ascending
    )

    fig = px.bar(
        chart_data,
        x="team",
        y=metric,
        title=title,
        color=metric,
        color_continuous_scale="Blues",
        template="plotly_dark"
    )

    fig.update_layout(
        height=450,
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        coloraxis_showscale=False,
        xaxis_title="NFL Team",
        yaxis_title=title,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    return fig


def player_line_chart(data, metric):

    chart_data = data.sort_values("week").copy()

    season_average = chart_data[metric].mean()

    metric_name = (
        metric.replace("_", " ")
        .replace("tds", "touchdowns")
        .title()
    )

    fig = px.bar(
        chart_data,
        x="week",
        y=metric,
        text=metric,
        title=(
            f"{metric_name} | "
            f"Season AVG: {season_average:.1f}"
        ),
        template="plotly_dark"
    )

    fig.update_traces(
        marker_color="#3B82F6",
        marker_line_width=0,
        textposition="outside",
        texttemplate="%{y:.0f}",
        textfont=dict(size=13),
        cliponaxis=False,
        hovertemplate=(
            "Week %{x}<br>"
            + metric_name
            + ": %{y:.0f}<extra></extra>"
        )
    )

    fig.update_layout(
        height=450,
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        font=dict(color="#F1F5F9"),
        title_font_size=20,
        bargap=0.25,
        showlegend=False,
        margin=dict(l=50, r=30, t=80, b=50)
    )

    fig.update_xaxes(
        title="Week",
        type="category",
        categoryorder="array",
        categoryarray=chart_data["week"].tolist()
    )

    fig.update_yaxes(
        title=metric_name,
        gridcolor="#263244",
        zeroline=True,
        tickformat=".0f"
    )

    return fig


def team_scatter_chart(data):

    fig = px.scatter(
        data,
        x="passing_yards_per_game",
        y="rushing_yards_per_game",
        text="team",
        hover_name="team",
        title="NFL Offensive Performance",
        template="plotly_dark"
    )

    fig.update_traces(
        marker=dict(
            size=12,
            color="#3B82F6"
        ),
        textposition="top center"
    )

    fig.update_layout(
        height=500,
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        xaxis_title="Passing Yards Per Game",
        yaxis_title="Rushing Yards Per Game"
    )

    return fig
