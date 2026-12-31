import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
COLOR = "#4C72B0"
SIZE = (8, 5)


def label(col):
    return col.replace("_", " ").title()


def finish(fig, ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    return fig


def pie_chart(df, col="room_type"):
    counts = df[col].value_counts()
    fig, ax = plt.subplots(figsize=SIZE)
    wedges, _ = ax.pie(counts, startangle=90)
    names = [f"{n} ({v / counts.sum():.1%})" for n, v in counts.items()]
    ax.legend(wedges, names, loc="center left", bbox_to_anchor=(1, 0.5))
    return finish(fig, ax, f"{label(col)} Share", "", "")


def histogram(df, col="price"):
    fig, ax = plt.subplots(figsize=SIZE)
    sns.histplot(df[col].dropna(), bins=30, color=COLOR, ax=ax)
    return finish(fig, ax, f"{label(col)} Distribution", label(col), "Listings")


def line_chart(df, date="last_review"):
    monthly = df.dropna(subset=[date]).set_index(date).resample("MS").size()
    fig, ax = plt.subplots(figsize=SIZE)
    ax.plot(monthly.index, monthly.values, color=COLOR, marker=".")
    return finish(fig, ax, "Listings by Month of Last Review", "Month", "Listings")


def bar_chart(df, category="neighbourhood_group", value="price"):
    avg = df.groupby(category)[value].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=SIZE)
    bars = ax.bar(avg.index, avg.values, color=COLOR)
    ax.bar_label(bars, fmt="%.0f")
    return finish(fig, ax, f"Average {label(value)} by {label(category)}",
                  label(category), f"Average {label(value)}")


def scatter_plot(df, x="number_of_reviews", y="availability_365"):
    sample = df.sample(min(len(df), 3000), random_state=1)
    fig, ax = plt.subplots(figsize=SIZE)
    sns.scatterplot(data=sample, x=x, y=y, s=15, alpha=0.4, color=COLOR, ax=ax)
    return finish(fig, ax, f"{label(x)} vs {label(y)}", label(x), label(y))


def box_plot(df, category="room_type", value="price"):
    fig, ax = plt.subplots(figsize=SIZE)
    sns.boxplot(data=df, x=category, y=value, color=COLOR, ax=ax)
    return finish(fig, ax, f"{label(value)} by {label(category)}",
                  label(category), label(value))


def heatmap(df):
    skip = ["id", "host_id"]
    numbers = df.select_dtypes(include="number").drop(columns=skip, errors="ignore")
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.heatmap(numbers.corr(), annot=True, fmt=".2f", cmap="coolwarm",
                vmin=-1, vmax=1, annot_kws={"size": 8}, ax=ax)
    return finish(fig, ax, "Correlation Matrix", "", "")


def area_chart(df, date="last_review"):
    monthly = df.dropna(subset=[date]).set_index(date).resample("MS").size()
    total = monthly.cumsum()
    fig, ax = plt.subplots(figsize=SIZE)
    ax.fill_between(total.index, total.values, color=COLOR, alpha=0.5)
    ax.plot(total.index, total.values, color=COLOR)
    return finish(fig, ax, "Cumulative Listings by Last Review Date",
                  "Month", "Total Listings")


def count_plot(df, col="cancellation_policy"):
    fig, ax = plt.subplots(figsize=SIZE)
    sns.countplot(data=df, x=col, order=df[col].value_counts().index,
                  color=COLOR, ax=ax)
    return finish(fig, ax, f"Listings by {label(col)}", label(col), "Listings")


def violin_plot(df, category="neighbourhood_group", value="availability_365"):
    fig, ax = plt.subplots(figsize=SIZE)
    sns.violinplot(data=df, x=category, y=value, color=COLOR, cut=0, ax=ax)
    return finish(fig, ax, f"{label(value)} by {label(category)}",
                  label(category), label(value))


ALL_CHARTS = [pie_chart, histogram, line_chart, bar_chart, scatter_plot,
              box_plot, heatmap, area_chart, count_plot, violin_plot]


if __name__ == "__main__":
    from filters import load_data

    data = load_data()
    os.makedirs("chart_images", exist_ok=True)
    for chart in ALL_CHARTS:
        fig = chart(data)
        fig.savefig(f"chart_images/{chart.__name__}.png", bbox_inches="tight")
        plt.close(fig)
        print("Ban gaya:", chart.__name__)