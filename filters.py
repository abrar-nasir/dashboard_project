import glob
import pandas as pd


def load_data():
    file = glob.glob("data/*.csv")[0]
    df = pd.read_csv(file, low_memory=False)

    # 1. Duplicate rows hatao
    df = df.drop_duplicates()

    # 2. Column names saaf karo
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # 3. Bekaar columns hatao (zyada tar khaali, lamba text, ya ek hi value)
    df = df.drop(columns=["license", "house_rules", "country", "country_code"],
                 errors="ignore")

    # 4. "$1,060 " jaise text ko number banao
    for col in ["price", "service_fee"]:
        text = df[col].str.replace(r"[$,\s]", "", regex=True)
        df[col] = pd.to_numeric(text, errors="coerce")

    # 5. Date banao, mustaqbil wali ghalat dates khaali karo
    df["last_review"] = pd.to_datetime(df["last_review"], format="%m/%d/%Y",
                                       errors="coerce")
    df.loc[df["last_review"] > "2022-12-31", "last_review"] = pd.NaT

    # 6. Spelling theek karo
    df["neighbourhood_group"] = df["neighbourhood_group"].replace(
        {"brookln": "Brooklyn", "manhatan": "Manhattan"})

    # 7. Na-mumkin values khaali karo
    df.loc[~df["minimum_nights"].between(1, 365), "minimum_nights"] = None
    df.loc[~df["availability_365"].between(0, 365), "availability_365"] = None

    # 8. Jin rows mein area ya price nahi, woh hatao
    df = df.dropna(subset=["neighbourhood_group", "price"])

    # 9. Baqi missing values bharo
    for col in ["number_of_reviews", "reviews_per_month"]:
        df[col] = df[col].fillna(0)

    for col in df.select_dtypes(include="number").columns:
        df[col] = df[col].fillna(df[col].median())

    df["instant_bookable"] = df["instant_bookable"].map({True: "Yes", False: "No"})

    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].fillna("Unknown")

    df["construction_year"] = df["construction_year"].astype(int)

    return df.reset_index(drop=True)


if __name__ == "__main__":
    data = load_data()
    data.info()
    print("Duplicates:", data.duplicated().sum())
    print(data["neighbourhood_group"].value_counts())
    print(data[["price", "minimum_nights", "availability_365"]].describe())
    print("Dates:", data["last_review"].min(), "se", data["last_review"].max())


def apply_filters(df, dates, areas, price, rooms, search):
    start, end = dates
    full_start = df["last_review"].min().date()
    full_end = df["last_review"].max().date()

    mask = df["price"].between(*price)

    # Poori date range ho to bina date wali listings bhi rakho
    if (start, end) != (full_start, full_end):
        day = df["last_review"].dt.date
        mask &= df["last_review"].notna() & (day >= start) & (day <= end)

    if areas:
        mask &= df["neighbourhood_group"].isin(areas)
    if rooms:
        mask &= df["room_type"].isin(rooms)
    if search:
        mask &= df["name"].str.contains(search, case=False, regex=False, na=False)

    return df[mask]