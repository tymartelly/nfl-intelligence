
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

    title = metric.replace("_", " ").title()

    fig = px.line(
        data.sort_values("week"),
        x="week",
        y=metric,
        markers=True,
        title=f"Weekly {title}",
        template="plotly_dark"
    )

    fig.update_traces(
        line=dict(
            color="#3B82F6",
            width=3
        ),
        marker=dict(size=8)
    )

    fig.update_layout(
        height=400,
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        xaxis_title="NFL Week",
        yaxis_title=title
    )

    fig.update_xaxes(dtick=1)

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
