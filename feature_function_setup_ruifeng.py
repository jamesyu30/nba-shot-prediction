# import numpy as np
# import pandas as pd 
# from sklearn.metrics import (
#     accuracy_score,
#     roc_auc_score,
#     log_loss,
#     brier_score_loss,
# )
# from sklearn.compose import ColumnTransformer
# from sklearn.preprocessing import OneHotEncoder, StandardScaler, SplineTransformer

# def load_data():
#     data_path = "nba_project_data/processed/train_with_player_bio.csv"

#     data = pd.read_csv(
#         data_path,
#         dtype={"GAME_ID": str},
#         low_memory=False,
#     )

#     return data

# def add_suhyeon_features(data):
#     data = data.copy()
#     data["exact_distance"] = np.sqrt(data["LOC_X"] ** 2+ (data["LOC_Y"] - 5.25) ** 2)
#     data["shot_angle"] = np.degrees(np.arctan2(abs(data["LOC_X"]),abs(data["LOC_Y"] - 5.25),))
#     data["is_corner_three"] = ((data["IS_THREE"] == 1)& (abs(data["LOC_X"]) >= 22)& (data["LOC_Y"] <= 14)).astype(int)
#     return data

# suhyeon_features = ["exact_distance","shot_angle","is_corner_three",]

# def create_shot_family(action_type):
#     action = str(action_type).lower()

#     if "dunk" in action:
#         return "dunk"
#     if "hook" in action:
#         return "hook"
#     if "tip" in action:
#         return "tip"
#     if "float" in action:
#         return "floater"
#     if "layup" in action or "finger roll" in action:
#         return "layup"
#     if "jump" in action or "shot" in action:
#         return "jump shot"

#     return "other"

# def add_mehrub_features(data):
#     data = data.copy()

#     data["shot_family"] = data["ACTION_TYPE"].apply(
#         create_shot_family
#     )

#     action_text = data["ACTION_TYPE"].astype(str).str.lower()

#     style_patterns = {
#         "style_driving": r"driving",
#         "style_pullup": r"pull-?up",
#         "style_stepback": r"step[- ]?back",
#         "style_fadeaway": r"fadeaway",
#         "style_cutting": r"cutting",
#         "style_running": r"running",
#     }

#     for feature_name, pattern in style_patterns.items():
#         data[feature_name] = (
#             action_text.str.contains(pattern, regex=True)
#             .astype(int)
#         )

#     return data

# mehrub_features = ["shot_family","style_driving","style_pullup","style_stepback","style_fadeaway","style_cutting","style_running",]

# team_abbreviations = {
#     "Atlanta Hawks": "ATL",
#     "Boston Celtics": "BOS",
#     "Brooklyn Nets": "BKN",
#     "Charlotte Hornets": "CHA",
#     "Chicago Bulls": "CHI",
#     "Cleveland Cavaliers": "CLE",
#     "Dallas Mavericks": "DAL",
#     "Denver Nuggets": "DEN",
#     "Detroit Pistons": "DET",
#     "Golden State Warriors": "GSW",
#     "Houston Rockets": "HOU",
#     "Indiana Pacers": "IND",
#     "LA Clippers": "LAC",
#     "Los Angeles Lakers": "LAL",
#     "Memphis Grizzlies": "MEM",
#     "Miami Heat": "MIA",
#     "Milwaukee Bucks": "MIL",
#     "Minnesota Timberwolves": "MIN",
#     "New Orleans Pelicans": "NOP",
#     "New York Knicks": "NYK",
#     "Oklahoma City Thunder": "OKC",
#     "Orlando Magic": "ORL",
#     "Philadelphia 76ers": "PHI",
#     "Phoenix Suns": "PHX",
#     "Portland Trail Blazers": "POR",
#     "Sacramento Kings": "SAC",
#     "San Antonio Spurs": "SAS",
#     "Toronto Raptors": "TOR",
#     "Utah Jazz": "UTA",
#     "Washington Wizards": "WAS",
# }

# def add_james_features(data):
#     data = data.copy()

#     data["LAST_2_SECONDS"] = (
#         data["SECONDS_LEFT_IN_PERIOD"] <= 2
#     ).astype(int)

#     data["LAST_10_SECONDS"] = (
#         data["SECONDS_LEFT_IN_PERIOD"] <= 10
#     ).astype(int)

#     data["FOURTH_QUARTER"] = (
#         data["QUARTER"] == 4
#     ).astype(int)

#     data["OVERTIME"] = (
#         data["QUARTER"] > 4
#     ).astype(int)

#     data["TEAM_ABV"] = data["TEAM_NAME"].map(team_abbreviations)

#     if data["TEAM_ABV"].isna().any():
#         raise ValueError("Some team names were not mapped")

#     data["IS_HOME"] = (
#         data["TEAM_ABV"] == data["HOME_TEAM"]
#     ).astype(int)

#     return data

# james_features = ["LAST_2_SECONDS","LAST_10_SECONDS","FOURTH_QUARTER","OVERTIME","IS_HOME",]

# def add_ousmane_features(data):
#     data = data.copy()

#     seasons = ["2021-22","2022-23","2023-24","2024-25",]

#     training_seasons = seasons[:3]
#     development_data = data[data["SEASON"].isin(training_seasons)]

#     zone_average = (development_data.groupby("BASIC_ZONE")["MADE"].mean())
#     player_zone_by_season = (
#         data.groupby(["PLAYER_ID", "BASIC_ZONE", "SEASON"])["MADE"]
#         .agg(makes="sum", shots="count")
#         .reset_index()
#     )

#     history_parts = []
#     for season_index, current_season in enumerate(seasons):
#         earlier_seasons = seasons[:season_index]

#         earlier_data = player_zone_by_season[
#             player_zone_by_season["SEASON"].isin(earlier_seasons)
#         ]

#         earlier_totals = (
#             earlier_data
#             .groupby(["PLAYER_ID", "BASIC_ZONE"])[["makes", "shots"]]
#             .sum()
#             .reset_index()
#         )

#         earlier_totals["SEASON"] = current_season
#         history_parts.append(earlier_totals)

#     player_zone_history = pd.concat(history_parts,ignore_index=True,)
#     player_zone_history["ZONE_AVERAGE"] = (player_zone_history["BASIC_ZONE"].map(zone_average))

#     K = 100
#     player_zone_history["PLAYER_ZONE_PCT"] = (player_zone_history["makes"]
#         + K * player_zone_history["ZONE_AVERAGE"]) / (
#         player_zone_history["shots"] + K
#     )

#     player_history_features = (
#         player_zone_history[
#             [
#                 "PLAYER_ID",
#                 "BASIC_ZONE",
#                 "SEASON",
#                 "shots",
#                 "PLAYER_ZONE_PCT",
#             ]
#         ]
#         .rename(columns={"shots": "PLAYER_ZONE_SHOTS"})
#     )

#     data = data.merge(
#         player_history_features,
#         on=["PLAYER_ID", "BASIC_ZONE", "SEASON"],
#         how="left",
#         validate="many_to_one",
#     )

#     data["PLAYER_ZONE_SHOTS"] = (data["PLAYER_ZONE_SHOTS"].fillna(0))
#     data["PLAYER_ZONE_PCT"] = (data["PLAYER_ZONE_PCT"].fillna(data["BASIC_ZONE"].map(zone_average)))

#     player_total_history = (
#         player_zone_history
#         .groupby(["PLAYER_ID", "SEASON"])["shots"]
#         .sum()
#         .rename("PLAYER_TOTAL_SHOTS")
#         .reset_index()
#     )

#     data = data.merge(
#         player_total_history,
#         on=["PLAYER_ID", "SEASON"],
#         how="left",
#         validate="many_to_one",
#     )

#     data["PLAYER_TOTAL_SHOTS"] = (data["PLAYER_TOTAL_SHOTS"].fillna(0))
#     data["IS_NEW_PLAYER"] = (data["PLAYER_TOTAL_SHOTS"] == 0).astype(int)
#     data["OPPONENT"] = np.where(
#         data["TEAM_ABV"] == data["HOME_TEAM"],
#         data["AWAY_TEAM"],
#         data["HOME_TEAM"],
#     )

#     data["SHOT_VS_EXPECTED"] = (data["MADE"]- data["BASIC_ZONE"].map(zone_average))

#     opponent_by_season = (
#         data.groupby(["OPPONENT", "SEASON"])["SHOT_VS_EXPECTED"]
#         .mean()
#         .reset_index(name="OPP_DEF_PREV")
#     )

#     opponent_by_season["OPP_DEF_PREV"] *= 100

#     next_season = {
#         "2021-22": "2022-23",
#         "2022-23": "2023-24",
#         "2023-24": "2024-25",
#     }

#     opponent_by_season["SEASON"] = (opponent_by_season["SEASON"].map(next_season))
#     opponent_by_season = opponent_by_season.dropna(subset=["SEASON"])

#     data = data.merge(
#         opponent_by_season,
#         on=["OPPONENT", "SEASON"],
#         how="left",
#         validate="many_to_one",
#     )

#     data["OPP_DEF_PREV"] = (data["OPP_DEF_PREV"].fillna(0))

#     return data

# ousmane_features = ["PLAYER_ZONE_PCT","PLAYER_ZONE_SHOTS","IS_NEW_PLAYER","OPP_DEF_PREV",]

# def prepare_data():
#     data = load_data()
#     official_weight = {1642377: 206,1642449: 245,}

#     data["PLAYER_WEIGHT"] = data["PLAYER_WEIGHT"].fillna(data["PLAYER_ID"].map(official_weight))

#     data = add_suhyeon_features(data)
#     data = add_mehrub_features(data)
#     data = add_james_features(data)
#     data = add_ousmane_features(data)

#     data = add_james_new_features(data)
#     data = add_ousmane_new_features(data)
#     data = add_mehrub_new_features(data)

#     return data

# def split_by_season(data):
#     development_train = data[data["SEASON"].isin(["2021-22", "2022-23", "2023-24"])].copy()
#     validation = data[data["SEASON"] == "2024-25"].copy()

#     spline = SplineTransformer(
#     n_knots=5,
#     degree=3,
#     include_bias=False,
#     )

#     train_spline = spline.fit_transform(
#         development_train[["exact_distance"]]
#     )
#     validation_spline = spline.transform(
#         validation[["exact_distance"]]
#     )

#     spline_columns = [
#         f"distance_spline_{i}"
#         for i in range(train_spline.shape[1])
#     ]

#     development_train[spline_columns] = train_spline
#     validation[spline_columns] = validation_spline

#     y_train = development_train["MADE"].copy()
#     y_validation = validation["MADE"].copy()

#     return (development_train,validation,y_train,y_validation,)

# def evaluate_model(y_true, y_probability):
#     y_prediction = (
#         np.asarray(y_probability) >= 0.5
#     ).astype(int)

#     return {
#         "Accuracy": accuracy_score(y_true, y_prediction),
#         "AUC": roc_auc_score(y_true, y_probability),
#         "Log Loss": log_loss(y_true, y_probability),
#         "Brier Score": brier_score_loss(
#             y_true, y_probability
#         ),
#     }

# def make_calibration_table(y_true, y_probability, bins=10):
#     results = pd.DataFrame({
#         "actual": np.asarray(y_true),
#         "predicted": np.asarray(y_probability),
#     })

#     results["probability_bin"] = pd.cut(
#         results["predicted"],
#         bins=np.linspace(0, 1, bins + 1),
#         include_lowest=True,
#     )

#     calibration = (
#         results.groupby("probability_bin", observed=False)
#         .agg(
#             count=("actual", "size"),
#             actual_make_rate=("actual", "mean"),
#             average_predicted_probability=("predicted", "mean"),
#         )
#         .reset_index()
#     )

#     return calibration

# def make_preprocessor(features, scale_numeric=False):
#     categorical_features = [
#         feature for feature in features
#         if feature in {"shot_family", "AGE_GROUP", "HEIGHT_GROUP", "WEIGHT_GROUP", 
#                        "DRAFT_GROUP", "COLLEGE_MODEL", "POSITION_MODEL", "COUNTRY_MODEL",
#                         "BASIC_ZONE", "ZONE_NAME", "ZONE_RANGE" }
#     ]

#     numeric_features = [
#         feature for feature in features
#         if feature not in categorical_features
#     ]

#     numeric_transformer = (
#         StandardScaler() if scale_numeric else "passthrough"
#     )

#     transformers = [
#         ("numeric", numeric_transformer, numeric_features)
#     ]

#     if categorical_features:
#         transformers.append(
#             (
#                 "categorical",
#                 OneHotEncoder(
#                     handle_unknown="ignore",
#                     sparse_output=False,
#                 ),
#                 categorical_features,
#             )
#         )

#     return ColumnTransformer(transformers)

# print("OK")

# ### this is something new new new
# james_new_features = [
#     "SCORE_MARGIN",
#     "SHOT_CLOCK_USED",
#     "SHOT_CLOCK_LEFT",
#     "SHOT_CLOCK_OFF",
# ]

# mehrub_new_features = [
#     "player_family_fg_blended",
#     "abs_score_margin",
#     "is_close_game",
#     "late_clock_flag",
#     "early_clock_flag",
#     "late_clock_pullup_stepback",
#     "early_clock_drive_cut",
#     "close_margin_drive_pullup",
# ]

# suhyeon_new_features = [
#     "BASIC_ZONE",
#     "ZONE_NAME",
#     "ZONE_RANGE",
#     "distance_spline_0",
#     "distance_spline_1",
#     "distance_spline_2",
#     "distance_spline_3",
#     "distance_spline_4",
#     "distance_spline_5",
# ]

# def add_ousmane_new_features(data, prior_weight=100):
#     data = data.copy()

#     data["IS_CLUTCH"] = (
#         (data["QUARTER"] >= 4)
#         & (data["SECONDS_LEFT_IN_PERIOD"] <= 300)
#         & (data["SCORE_MARGIN"].abs() <= 5)
#     ).astype(int)

#     data["_history_date"] = pd.to_datetime(
#         data["GAME_DATE"],
#         format="%m-%d-%Y",
#     )

#     training_seasons = ["2021-22", "2022-23", "2023-24"]
#     train_mask = data["SEASON"].isin(training_seasons)
#     validation_mask = data["SEASON"] == "2024-25"

#     history_train = data.loc[train_mask].copy()
#     history_validation = data.loc[validation_mask].copy()

#     player_day = (
#         history_train
#         .groupby(["PLAYER_ID", "BASIC_ZONE", "_history_date"])["MADE"]
#         .agg(makes="sum", shots="count")
#         .reset_index()
#         .sort_values(["PLAYER_ID", "BASIC_ZONE", "_history_date"])
#     )

#     player_group = player_day.groupby(["PLAYER_ID", "BASIC_ZONE"])

#     player_day["earlier_makes"] = (
#         player_group["makes"].cumsum() - player_day["makes"]
#     )
#     player_day["earlier_shots"] = (
#         player_group["shots"].cumsum() - player_day["shots"]
#     )

#     zone_day = (
#         history_train
#         .groupby(["BASIC_ZONE", "_history_date"])["MADE"]
#         .agg(zone_makes="sum", zone_shots="count")
#         .reset_index()
#         .sort_values(["BASIC_ZONE", "_history_date"])
#     )

#     zone_group = zone_day.groupby("BASIC_ZONE")

#     zone_day["earlier_zone_makes"] = (
#         zone_group["zone_makes"].cumsum() - zone_day["zone_makes"]
#     )
#     zone_day["earlier_zone_shots"] = (
#         zone_group["zone_shots"].cumsum() - zone_day["zone_shots"]
#     )

#     player_day = player_day.merge(
#         zone_day[[
#             "BASIC_ZONE",
#             "_history_date",
#             "earlier_zone_makes",
#             "earlier_zone_shots",
#         ]],
#         on=["BASIC_ZONE", "_history_date"],
#         how="left",
#         validate="many_to_one",
#     )

#     zone_prior = (
#         player_day["earlier_zone_makes"]
#         / player_day["earlier_zone_shots"].replace(0, np.nan)
#     ).fillna(0.5)

#     player_day["PLAYER_ZONE_PCT_NEW"] = (
#         player_day["earlier_makes"] + prior_weight * zone_prior
#     ) / (
#         player_day["earlier_shots"] + prior_weight
#     )
#     player_day["PLAYER_ZONE_SHOTS_NEW"] = player_day["earlier_shots"]

#     train_keys = pd.MultiIndex.from_frame(
#         history_train[["PLAYER_ID", "BASIC_ZONE", "_history_date"]]
#     )
#     train_lookup = player_day.set_index(
#         ["PLAYER_ID", "BASIC_ZONE", "_history_date"]
#     )

#     data.loc[train_mask, "PLAYER_ZONE_PCT_NEW"] = (
#         train_lookup["PLAYER_ZONE_PCT_NEW"]
#         .reindex(train_keys)
#         .to_numpy()
#     )
#     data.loc[train_mask, "PLAYER_ZONE_SHOTS_NEW"] = (
#         train_lookup["PLAYER_ZONE_SHOTS_NEW"]
#         .reindex(train_keys)
#         .to_numpy()
#     )

#     player_totals = (
#         history_train
#         .groupby(["PLAYER_ID", "BASIC_ZONE"])["MADE"]
#         .agg(makes="sum", shots="count")
#     )
#     zone_totals = (
#         history_train
#         .groupby("BASIC_ZONE")["MADE"]
#         .agg(zone_makes="sum", zone_shots="count")
#     )

#     validation_keys = pd.MultiIndex.from_frame(
#         history_validation[["PLAYER_ID", "BASIC_ZONE"]]
#     )

#     validation_makes = (
#         player_totals["makes"]
#         .reindex(validation_keys)
#         .fillna(0)
#         .to_numpy()
#     )
#     validation_shots = (
#         player_totals["shots"]
#         .reindex(validation_keys)
#         .fillna(0)
#         .to_numpy()
#     )
#     validation_prior = (
#         history_validation["BASIC_ZONE"]
#         .map(zone_totals["zone_makes"] / zone_totals["zone_shots"])
#         .fillna(0.5)
#         .to_numpy()
#     )

#     data.loc[validation_mask, "PLAYER_ZONE_PCT_NEW"] = (
#         validation_makes + prior_weight * validation_prior
#     ) / (
#         validation_shots + prior_weight
#     )
#     data.loc[validation_mask, "PLAYER_ZONE_SHOTS_NEW"] = (
#         validation_shots
#     )

#     data = data.drop(columns="_history_date")

#     return data

# ousmane_new_features = [
#     "IS_CLUTCH",
#     "PLAYER_ZONE_PCT_NEW",
#     "PLAYER_ZONE_SHOTS_NEW",
# ]

# def add_james_new_features(data, pbp_path="train_with_pbp.csv"):
#     data = data.copy()
#     pbp = pd.read_csv(
#         pbp_path,
#         dtype={"GAME_ID": str},
#         low_memory=False,
#     )

#     if len(data) != len(pbp):
#         raise ValueError("row not match")

#     for column in ["GAME_ID", "PLAYER_ID", "QUARTER", "MADE"]:
#         if not (
#             data[column].reset_index(drop=True).astype(str)
#             == pbp[column].reset_index(drop=True).astype(str)
#         ).all():
#             raise ValueError(f"{column} something wrong")

#     for column in james_new_features:
#         data[column] = pbp[column].to_numpy()

#     return data

# def add_mehrub_new_features(data):
#     data = data.copy()

#     margin_abs = data["SCORE_MARGIN"].abs()

#     data["abs_score_margin"] = margin_abs
#     data["is_close_game"] = (margin_abs <= 5).astype(int)
#     data["late_clock_flag"] = (data["SHOT_CLOCK_LEFT"] <= 4).astype(int)
#     data["early_clock_flag"] = (data["SHOT_CLOCK_LEFT"] >= 16).astype(int)

#     data["late_clock_pullup_stepback"] = (
#         (data["SHOT_CLOCK_LEFT"] <= 4)
#         & (
#             (data["style_pullup"] == 1)
#             | (data["style_stepback"] == 1)
#         )
#     ).astype(int)

#     data["early_clock_drive_cut"] = (
#         (data["SHOT_CLOCK_LEFT"] >= 16)
#         & (
#             (data["style_driving"] == 1)
#             | (data["style_cutting"] == 1)
#         )
#     ).astype(int)

#     data["close_margin_drive_pullup"] = (
#         (margin_abs <= 5)
#         & (
#             (data["style_driving"] == 1)
#             | (data["style_pullup"] == 1)
#         )
#     ).astype(int)

#     data["player_family_fg_blended"] = np.nan
#     seasons = ["2021-22", "2022-23", "2023-24", "2024-25"]

#     for index, current_season in enumerate(seasons):
#         current_mask = data["SEASON"] == current_season
#         current = data.loc[current_mask]

#         if current.empty:
#             continue

#         if index == 0:
#             data.loc[current_mask, "player_family_fg_blended"] = 0.5
#             continue

#         earlier = data[data["SEASON"].isin(seasons[:index])]

#         family_average = earlier.groupby("shot_family")["MADE"].mean()

#         player_stats = earlier.groupby(
#             ["PLAYER_ID", "shot_family"]
#         )["MADE"].agg(["sum", "count"])

#         current_keys = pd.MultiIndex.from_frame(
#             current[["PLAYER_ID", "shot_family"]]
#         )

#         makes = (
#             player_stats["sum"]
#             .reindex(current_keys)
#             .fillna(0)
#             .to_numpy()
#         )
#         attempts = (
#             player_stats["count"]
#             .reindex(current_keys)
#             .fillna(0)
#             .to_numpy()
#         )
#         prior = (
#             current["shot_family"]
#             .map(family_average)
#             .fillna(0.5)
#             .to_numpy()
#         )

#         blended = (makes + 30 * prior) / (attempts + 30)
#         data.loc[current_mask, "player_family_fg_blended"] = blended

#     return data

"""
NBA shot prediction: feature preparation
Each row represents one shot. The goal is to predict MADE (1 or 0)
"""

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    roc_auc_score,
    log_loss,
    brier_score_loss,
)
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import (
    OneHotEncoder,
    StandardScaler,
    SplineTransformer,
)


def load_data():
    data_path = "train_ast_form.csv"

    data = pd.read_csv(
        data_path,
        dtype={"GAME_ID": str},
        low_memory=False,
    )

    return data

# Suhyeon: use the shot coordinates to calculate the exact
# distance, shot angle, and whether it is a corner three
def add_suhyeon_features(data):
    data = data.copy()

    data["exact_distance"] = np.sqrt(
        data["LOC_X"] ** 2
        + (data["LOC_Y"] - 5.25) ** 2
    )

    data["shot_angle"] = np.degrees(
        np.arctan2(
            abs(data["LOC_X"]),
            abs(data["LOC_Y"] - 5.25),
        )
    )

    data["is_corner_three"] = (
        (data["IS_THREE"] == 1)
        & (abs(data["LOC_X"]) >= 22)
        & (data["LOC_Y"] <= 14)
    ).astype(int)

    return data

# Mehrub group detailed ACTION_TYPE names into broader shot
# families and identify styles such as driving or step-back
def create_shot_family(action_type):
    action = str(action_type).lower()

    if "dunk" in action:
        return "dunk"
    if "hook" in action:
        return "hook"
    if "tip" in action:
        return "tip"
    if "float" in action:
        return "floater"
    if "layup" in action or "finger roll" in action:
        return "layup"
    if "jump" in action or "shot" in action:
        return "jump shot"

    return "other"

def add_mehrub_features(data):
    data = data.copy()

    data["shot_family"] = data["ACTION_TYPE"].apply(
        create_shot_family
    )

    action_text = data["ACTION_TYPE"].astype(str).str.lower()

    style_patterns = {
        "style_driving": r"driving",
        "style_pullup": r"pull-?up",
        "style_stepback": r"step[- ]?back",
        "style_fadeaway": r"fadeaway",
        "style_cutting": r"cutting",
        "style_running": r"running",
    }

    for feature_name, pattern in style_patterns.items():
        data[feature_name] = (
            action_text.str.contains(pattern, regex=True)
            .astype(int)
        )

    return data

# James: create indicators for late-period shots, the fourth
# quarter, overtime, and whether the shooter is on the home team.
team_abbreviations = {
    "Atlanta Hawks": "ATL",
    "Boston Celtics": "BOS",
    "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA",
    "Chicago Bulls": "CHI",
    "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL",
    "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW",
    "Houston Rockets": "HOU",
    "Indiana Pacers": "IND",
    "LA Clippers": "LAC",
    "Los Angeles Lakers": "LAL",
    "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA",
    "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN",
    "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK",
    "Oklahoma City Thunder": "OKC",
    "Orlando Magic": "ORL",
    "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX",
    "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC",
    "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA",
    "Washington Wizards": "WAS",
}

def add_james_features(data):
    data = data.copy()

    data["LAST_2_SECONDS"] = (
        data["SECONDS_LEFT_IN_PERIOD"] <= 2
    ).astype(int)

    data["LAST_10_SECONDS"] = (
        data["SECONDS_LEFT_IN_PERIOD"] <= 10
    ).astype(int)

    data["FOURTH_QUARTER"] = (
        data["QUARTER"] == 4
    ).astype(int)

    data["OVERTIME"] = (
        data["QUARTER"] > 4
    ).astype(int)

    data["TEAM_ABV"] = data["TEAM_NAME"].map(
        team_abbreviations
    )

    if data["TEAM_ABV"].isna().any():
        raise ValueError(
            "Some team names were not mapped"
        )

    data["IS_HOME"] = (
        data["TEAM_ABV"] == data["HOME_TEAM"]
    ).astype(int)

    return data

# Ousmane: use previous seasons to describe a player's history
# in each court zone and the opponent's previous defensive results.
def add_ousmane_features(data):
    data = data.copy()

    seasons = [
        "2021-22",
        "2022-23",
        "2023-24",
        "2024-25",
    ]

    training_seasons = seasons[:3]

    development_data = data[
        data["SEASON"].isin(training_seasons)
    ]

    zone_average = (
        development_data
        .groupby("BASIC_ZONE")["MADE"]
        .mean()
    )

    player_zone_by_season = (
        data.groupby(
            ["PLAYER_ID", "BASIC_ZONE", "SEASON"]
        )["MADE"]
        .agg(makes="sum", shots="count")
        .reset_index()
    )

    history_parts = []

    for season_index, current_season in enumerate(seasons):
        earlier_seasons = seasons[:season_index]

        earlier_data = player_zone_by_season[
            player_zone_by_season["SEASON"].isin(
                earlier_seasons
            )
        ]

        earlier_totals = (
            earlier_data
            .groupby(
                ["PLAYER_ID", "BASIC_ZONE"]
            )[["makes", "shots"]]
            .sum()
            .reset_index()
        )

        earlier_totals["SEASON"] = current_season
        history_parts.append(earlier_totals)

    player_zone_history = pd.concat(
        history_parts,
        ignore_index=True,
    )

    player_zone_history["ZONE_AVERAGE"] = (
        player_zone_history["BASIC_ZONE"]
        .map(zone_average)
    )

    K = 100

    player_zone_history["PLAYER_ZONE_PCT"] = (
        player_zone_history["makes"]
        + K * player_zone_history["ZONE_AVERAGE"]
    ) / (
        player_zone_history["shots"] + K
    )

    player_history_features = (
        player_zone_history[
            [
                "PLAYER_ID",
                "BASIC_ZONE",
                "SEASON",
                "shots",
                "PLAYER_ZONE_PCT",
            ]
        ]
        .rename(
            columns={"shots": "PLAYER_ZONE_SHOTS"}
        )
    )

    data = data.merge(
        player_history_features,
        on=["PLAYER_ID", "BASIC_ZONE", "SEASON"],
        how="left",
        validate="many_to_one",
    )

    data["PLAYER_ZONE_SHOTS"] = (
        data["PLAYER_ZONE_SHOTS"].fillna(0)
    )

    data["PLAYER_ZONE_PCT"] = (
        data["PLAYER_ZONE_PCT"].fillna(
            data["BASIC_ZONE"].map(zone_average)
        )
    )

    player_total_history = (
        player_zone_history
        .groupby(
            ["PLAYER_ID", "SEASON"]
        )["shots"]
        .sum()
        .rename("PLAYER_TOTAL_SHOTS")
        .reset_index()
    )

    data = data.merge(
        player_total_history,
        on=["PLAYER_ID", "SEASON"],
        how="left",
        validate="many_to_one",
    )

    data["PLAYER_TOTAL_SHOTS"] = (
        data["PLAYER_TOTAL_SHOTS"].fillna(0)
    )

    data["IS_NEW_PLAYER"] = (
        data["PLAYER_TOTAL_SHOTS"] == 0
    ).astype(int)

    data["OPPONENT"] = np.where(
        data["TEAM_ABV"] == data["HOME_TEAM"],
        data["AWAY_TEAM"],
        data["HOME_TEAM"],
    )

    data["SHOT_VS_EXPECTED"] = (
        data["MADE"]
        - data["BASIC_ZONE"].map(zone_average)
    )

    opponent_by_season = (
        data.groupby(
            ["OPPONENT", "SEASON"]
        )["SHOT_VS_EXPECTED"]
        .mean()
        .reset_index(name="OPP_DEF_PREV")
    )

    opponent_by_season["OPP_DEF_PREV"] *= 100

    next_season = {
        "2021-22": "2022-23",
        "2022-23": "2023-24",
        "2023-24": "2024-25",
    }

    opponent_by_season["SEASON"] = (
        opponent_by_season["SEASON"]
        .map(next_season)
    )

    opponent_by_season = (
        opponent_by_season
        .dropna(subset=["SEASON"])
    )

    data = data.merge(
        opponent_by_season,
        on=["OPPONENT", "SEASON"],
        how="left",
        validate="many_to_one",
    )

    data["OPP_DEF_PREV"] = (
        data["OPP_DEF_PREV"].fillna(0)
    )

    return data

# some new feature

# identify close late game situations and calculate
# player-zone history using games before the current date
def add_ousmane_new_features(
    data,
    prior_weight=100,
):
    data = data.copy()

    data["IS_CLUTCH"] = (
        (data["QUARTER"] >= 4)
        & (data["SECONDS_LEFT_IN_PERIOD"] <= 300)
        & (data["SCORE_MARGIN"].abs() <= 5)
    ).astype(int)

    data["_history_date"] = pd.to_datetime(
        data["GAME_DATE"],
        format="%m-%d-%Y",
    )

    training_seasons = [
        "2021-22",
        "2022-23",
        "2023-24",
    ]

    train_mask = data["SEASON"].isin(
        training_seasons
    )

    validation_mask = (
        data["SEASON"] == "2024-25"
    )

    history_train = data.loc[
        train_mask
    ].copy()

    history_validation = data.loc[
        validation_mask
    ].copy()

    player_day = (
        history_train
        .groupby(
            [
                "PLAYER_ID",
                "BASIC_ZONE",
                "_history_date",
            ]
        )["MADE"]
        .agg(makes="sum", shots="count")
        .reset_index()
        .sort_values(
            [
                "PLAYER_ID",
                "BASIC_ZONE",
                "_history_date",
            ]
        )
    )

    player_group = player_day.groupby(
        ["PLAYER_ID", "BASIC_ZONE"]
    )

    player_day["earlier_makes"] = (
        player_group["makes"].cumsum()
        - player_day["makes"]
    )

    player_day["earlier_shots"] = (
        player_group["shots"].cumsum()
        - player_day["shots"]
    )

    zone_day = (
        history_train
        .groupby(
            [
                "BASIC_ZONE",
                "_history_date",
            ]
        )["MADE"]
        .agg(
            zone_makes="sum",
            zone_shots="count",
        )
        .reset_index()
        .sort_values(
            [
                "BASIC_ZONE",
                "_history_date",
            ]
        )
    )

    zone_group = zone_day.groupby(
        "BASIC_ZONE"
    )

    zone_day["earlier_zone_makes"] = (
        zone_group["zone_makes"].cumsum()
        - zone_day["zone_makes"]
    )

    zone_day["earlier_zone_shots"] = (
        zone_group["zone_shots"].cumsum()
        - zone_day["zone_shots"]
    )

    player_day = player_day.merge(
        zone_day[
            [
                "BASIC_ZONE",
                "_history_date",
                "earlier_zone_makes",
                "earlier_zone_shots",
            ]
        ],
        on=[
            "BASIC_ZONE",
            "_history_date",
        ],
        how="left",
        validate="many_to_one",
    )

    zone_prior = (
        player_day["earlier_zone_makes"]
        / player_day[
            "earlier_zone_shots"
        ].replace(0, np.nan)
    ).fillna(0.5)

    player_day["PLAYER_ZONE_PCT_NEW"] = (
        player_day["earlier_makes"]
        + prior_weight * zone_prior
    ) / (
        player_day["earlier_shots"]
        + prior_weight
    )

    player_day["PLAYER_ZONE_SHOTS_NEW"] = (
        player_day["earlier_shots"]
    )

    train_keys = pd.MultiIndex.from_frame(
        history_train[
            [
                "PLAYER_ID",
                "BASIC_ZONE",
                "_history_date",
            ]
        ]
    )

    train_lookup = player_day.set_index(
        [
            "PLAYER_ID",
            "BASIC_ZONE",
            "_history_date",
        ]
    )

    data.loc[
        train_mask,
        "PLAYER_ZONE_PCT_NEW",
    ] = (
        train_lookup["PLAYER_ZONE_PCT_NEW"]
        .reindex(train_keys)
        .to_numpy()
    )

    data.loc[
        train_mask,
        "PLAYER_ZONE_SHOTS_NEW",
    ] = (
        train_lookup["PLAYER_ZONE_SHOTS_NEW"]
        .reindex(train_keys)
        .to_numpy()
    )

    player_totals = (
        history_train
        .groupby(
            ["PLAYER_ID", "BASIC_ZONE"]
        )["MADE"]
        .agg(makes="sum", shots="count")
    )

    zone_totals = (
        history_train
        .groupby("BASIC_ZONE")["MADE"]
        .agg(
            zone_makes="sum",
            zone_shots="count",
        )
    )

    validation_keys = (
        pd.MultiIndex.from_frame(
            history_validation[
                ["PLAYER_ID", "BASIC_ZONE"]
            ]
        )
    )

    validation_makes = (
        player_totals["makes"]
        .reindex(validation_keys)
        .fillna(0)
        .to_numpy()
    )

    validation_shots = (
        player_totals["shots"]
        .reindex(validation_keys)
        .fillna(0)
        .to_numpy()
    )

    validation_prior = (
        history_validation["BASIC_ZONE"]
        .map(
            zone_totals["zone_makes"]
            / zone_totals["zone_shots"]
        )
        .fillna(0.5)
        .to_numpy()
    )

    data.loc[
        validation_mask,
        "PLAYER_ZONE_PCT_NEW",
    ] = (
        validation_makes
        + prior_weight * validation_prior
    ) / (
        validation_shots
        + prior_weight
    )

    data.loc[
        validation_mask,
        "PLAYER_ZONE_SHOTS_NEW",
    ] = validation_shots

    data = data.drop(
        columns="_history_date"
    )

    return data

# combine shot style with score margin and shot-clock
def add_mehrub_new_features(data):
    data = data.copy()

    margin_abs = data["SCORE_MARGIN"].abs()

    data["abs_score_margin"] = margin_abs

    data["is_close_game"] = (
        margin_abs <= 5
    ).astype(int)

    data["late_clock_flag"] = (
        data["SHOT_CLOCK_LEFT"] <= 4
    ).astype(int)

    data["early_clock_flag"] = (
        data["SHOT_CLOCK_LEFT"] >= 16
    ).astype(int)

    data["late_clock_pullup_stepback"] = (
        (data["SHOT_CLOCK_LEFT"] <= 4)
        & (
            (data["style_pullup"] == 1)
            | (data["style_stepback"] == 1)
        )
    ).astype(int)

    data["early_clock_drive_cut"] = (
        (data["SHOT_CLOCK_LEFT"] >= 16)
        & (
            (data["style_driving"] == 1)
            | (data["style_cutting"] == 1)
        )
    ).astype(int)

    data["close_margin_drive_pullup"] = (
        (margin_abs <= 5)
        & (
            (data["style_driving"] == 1)
            | (data["style_pullup"] == 1)
        )
    ).astype(int)

    data["player_family_fg_blended"] = np.nan

    seasons = [
        "2021-22",
        "2022-23",
        "2023-24",
        "2024-25",
    ]

    for index, current_season in enumerate(seasons):
        current_mask = (
            data["SEASON"] == current_season
        )

        current = data.loc[current_mask]

        if current.empty:
            continue

        if index == 0:
            data.loc[
                current_mask,
                "player_family_fg_blended",
            ] = 0.5
            continue

        earlier = data[
            data["SEASON"].isin(
                seasons[:index]
            )
        ]

        family_average = (
            earlier
            .groupby("shot_family")["MADE"]
            .mean()
        )

        player_stats = (
            earlier
            .groupby(
                ["PLAYER_ID", "shot_family"]
            )["MADE"]
            .agg(["sum", "count"])
        )

        current_keys = (
            pd.MultiIndex.from_frame(
                current[
                    ["PLAYER_ID", "shot_family"]
                ]
            )
        )

        makes = (
            player_stats["sum"]
            .reindex(current_keys)
            .fillna(0)
            .to_numpy()
        )

        attempts = (
            player_stats["count"]
            .reindex(current_keys)
            .fillna(0)
            .to_numpy()
        )

        prior = (
            current["shot_family"]
            .map(family_average)
            .fillna(0.5)
            .to_numpy()
        )

        blended = (
            makes + 30 * prior
        ) / (
            attempts + 30
        )

        data.loc[
            current_mask,
            "player_family_fg_blended",
        ] = blended

    return data

# all features

suhyeon_features = [
    "exact_distance",
    "shot_angle",
    "is_corner_three",
    "BASIC_ZONE",
    "ZONE_NAME",
    "ZONE_RANGE",
    "distance_spline_0",
    "distance_spline_1",
    "distance_spline_2",
    "distance_spline_3",
    "distance_spline_4",
    "distance_spline_5",
]

mehrub_features = [
    "shot_family",
    "style_driving",
    "style_pullup",
    "style_stepback",
    "style_fadeaway",
    "style_cutting",
    "style_running",
    "player_family_fg_blended",
    "abs_score_margin",
    "is_close_game",
    "late_clock_flag",
    "early_clock_flag",
    "late_clock_pullup_stepback",
    "early_clock_drive_cut",
    "close_margin_drive_pullup",
]

james_features = [
    "IS_HOME",
    "LAST_2_SECONDS",
    "LAST_10_SECONDS",
    "FOURTH_QUARTER",
    "HOME_TEAM",
    "PREV_EVENT",
    "SHOT_CLOCK_OFF",
    "SHOT_CLOCK_USED",
    "STINT_SECS",
    "GAME_SECS_PLAYED",
    "SCORE_MARGIN",
    "FG_PCT_DELTA_L10",
    "FGA_LAST10",
    "AST_SHARE",
]

ousmane_features = [
    "PLAYER_ZONE_PCT",
    "PLAYER_ZONE_SHOTS",
    "IS_NEW_PLAYER",
    "OPP_DEF_PREV",
    "IS_CLUTCH",
    "PLAYER_ZONE_PCT_NEW",
    "PLAYER_ZONE_SHOTS_NEW",
]


def prepare_data():
    data = load_data()

    official_weight = {
        1642377: 206,
        1642449: 245,
    }

    data["PLAYER_WEIGHT"] = (
        data["PLAYER_WEIGHT"]
        .fillna(
            data["PLAYER_ID"].map(
                official_weight
            )
        )
    )

    data = add_suhyeon_features(data)
    data = add_mehrub_features(data)
    data = add_james_features(data)
    data = add_ousmane_features(data)

    data = add_ousmane_new_features(data)
    data = add_mehrub_new_features(data)

    return data


def split_by_season(data):
    development_train = data[
        data["SEASON"].isin(
            [
                "2021-22",
                "2022-23",
                "2023-24",
            ]
        )
    ].copy()

    validation = data[
        data["SEASON"] == "2024-25"
    ].copy()

    spline = SplineTransformer(
        n_knots=5,
        degree=3,
        include_bias=False,
    )

    train_spline = spline.fit_transform(
        development_train[
            ["exact_distance"]
        ]
    )

    validation_spline = spline.transform(
        validation[
            ["exact_distance"]
        ]
    )

    spline_columns = [
        f"distance_spline_{i}"
        for i in range(
            train_spline.shape[1]
        )
    ]

    development_train[
        spline_columns
    ] = train_spline

    validation[
        spline_columns
    ] = validation_spline

    y_train = (
        development_train["MADE"].copy()
    )

    y_validation = (
        validation["MADE"].copy()
    )

    return (
        development_train,
        validation,
        y_train,
        y_validation,
    )

# accuracy / AUC / Log Loss / Brier Score
def evaluate_model(
    y_true,
    y_probability,
):
    y_prediction = (
        np.asarray(y_probability) >= 0.5
    ).astype(int)

    return {
        "Accuracy": accuracy_score(
            y_true,
            y_prediction,
        ),
        "AUC": roc_auc_score(
            y_true,
            y_probability,
        ),
        "Log Loss": log_loss(
            y_true,
            y_probability,
        ),
        "Brier Score": brier_score_loss(
            y_true,
            y_probability,
        ),
    }

# calibration 
def make_calibration_table(
    y_true,
    y_probability,
    bins=10,
):
    results = pd.DataFrame({
        "actual": np.asarray(y_true),
        "predicted": np.asarray(
            y_probability
        ),
    })

    results["probability_bin"] = pd.cut(
        results["predicted"],
        bins=np.linspace(
            0,
            1,
            bins + 1,
        ),
        include_lowest=True,
    )

    calibration = (
        results
        .groupby(
            "probability_bin",
            observed=False,
        )
        .agg(
            count=("actual", "size"),
            actual_make_rate=(
                "actual",
                "mean",
            ),
            average_predicted_probability=(
                "predicted",
                "mean",
            ),
        )
        .reset_index()
    )

    return calibration

def make_preprocessor(
    features,
    scale_numeric=False,
):
    categorical_names = {
        "shot_family",
        "AGE_GROUP",
        "HEIGHT_GROUP",
        "WEIGHT_GROUP",
        "DRAFT_GROUP",
        "COLLEGE_MODEL",
        "POSITION_MODEL",
        "COUNTRY_MODEL",
        "BASIC_ZONE",
        "ZONE_NAME",
        "ZONE_RANGE",
        "HOME_TEAM",
        "PREV_EVENT",
        "QUARTER",
    }

    categorical_features = [
        feature
        for feature in features
        if feature in categorical_names
    ]

    numeric_features = [
        feature
        for feature in features
        if feature not in categorical_names
    ]

    numeric_transformer = (
        StandardScaler()
        if scale_numeric
        else "passthrough"
    )

    transformers = [
        (
            "numeric",
            numeric_transformer,
            numeric_features,
        )
    ]

    if categorical_features:
        transformers.append(
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False,
                ),
                categorical_features,
            )
        )

    return ColumnTransformer(
        transformers
    )

def fill_missing_from_train(train_data, validation_data, features):
    train_data = train_data.copy()
    validation_data = validation_data.copy()

    categorical_names = {
        "shot_family",
        "BASIC_ZONE",
        "ZONE_NAME",
        "ZONE_RANGE",
        "HOME_TEAM",
        "PREV_EVENT",
        "QUARTER",
        "AGE_GROUP",
        "HEIGHT_GROUP",
        "WEIGHT_GROUP",
        "DRAFT_GROUP",
        "COLLEGE_MODEL",
        "POSITION_MODEL",
        "COUNTRY_MODEL",
    }

    for feature in features:
        if feature in categorical_names:
            train_data[feature] = (
                train_data[feature]
                .astype("object")
                .fillna("Missing")
                .astype(str)
            )
            validation_data[feature] = (
                validation_data[feature]
                .astype("object")
                .fillna("Missing")
                .astype(str)
            )
        else:
            train_median = train_data[feature].median()

            if pd.isna(train_median):
                raise ValueError(
                    f"{feature} is entirely missing in training data"
                )

            train_data[feature] = (
                train_data[feature].fillna(train_median)
            )
            validation_data[feature] = (
                validation_data[feature].fillna(train_median)
            )

    return train_data, validation_data