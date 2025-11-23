from typing import Optional, Dict, List, Set

import pandas as pd

from app.extracting.extracted_info import ExtractedInfo
from app.extracting.lemmas import (
    FIGURE_LEMMAS,
    FEATURE_LEMMAS,
    PROPERTY_LEMMAS,
    TARGET_LEMMAS,
)


class Extractor:
    def __init__(self, conllu_df: pd.DataFrame):
        self.df = conllu_df
        self.figure = ExtractedInfo()

    def extract(self) -> ExtractedInfo:
        if self.df.empty:
            return self.figure

        self.figure.figure = self._extract_figure()
        self.figure.features = self._extract_features()
        self.figure.properties = self._extract_properties()
        self.figure.target = self._extract_target()

        return self.figure

    def _extract_figure(self) -> Optional[str]:
        fig = self.df[self.df["LEMMA"].isin(FIGURE_LEMMAS)]
        if not fig.empty:
            return fig["LEMMA"].iloc[0]
        return None

    def _extract_properties(self) -> Dict[str, List[float]]:
        props: Dict[str, List[float]] = {}
        num_tokens = self.df[self.df["UPOS"] == "NUM"]

        for _, token in num_tokens.iterrows():
            try:
                value = float(str(token["FORM"]).replace(",", "."))
            except ValueError:
                continue

            prop_name = self._find_property_owner_tree(token)

            if not prop_name:
                prop_name = self._find_property_owner_linear(token)

            if prop_name:
                props.setdefault(prop_name, []).append(value)

        return props

    def _find_property_owner_tree(
        self, token: pd.Series, depth: int = 0
    ) -> Optional[str]:
        if depth > 3:
            return None

        head_id = token["HEAD"]
        if pd.isna(head_id) or head_id == 0:
            return None

        parent = self.df[self.df["ID"] == head_id]
        if parent.empty:
            return None

        parent_lemma = parent.iloc[0]["LEMMA"]
        if parent_lemma in PROPERTY_LEMMAS:
            return parent_lemma

        if parent.iloc[0]["UPOS"] in ["ADP", "CCONJ"] or parent_lemma in [
            "дорівнювати",
            "становити",
            "бути",
        ]:
            return self._find_property_owner_tree(parent.iloc[0], depth + 1)

        return self._find_property_owner_tree(parent.iloc[0], depth + 1)

    def _find_property_owner_linear(self, token: pd.Series) -> Optional[str]:
        token_id = token["ID"]
        window = 3

        candidates = self.df[
            (self.df["ID"] >= token_id - window)
            & (self.df["ID"] <= token_id + window)
            & (self.df["ID"] != token_id)
        ].copy()

        candidates["dist"] = abs(candidates["ID"] - token_id)
        candidates = candidates.sort_values("dist")

        for _, row in candidates.iterrows():
            if row["LEMMA"] in PROPERTY_LEMMAS:
                return row["LEMMA"]
        return None

    def _extract_features(self) -> Set[str]:
        return set(self.df[self.df["LEMMA"].isin(FEATURE_LEMMAS)]["LEMMA"].tolist())

    def _extract_target(self) -> Optional[str]:
        if self._extract_goal_by_existence():
            return "існування"

        if self._extract_goal_type():
            return "тип"

        goal = self._extract_goal_by_verb()
        if goal:
            return goal

        goal = self._extract_goal_by_question()
        if goal:
            return goal

        return None

    def _extract_goal_by_existence(self) -> bool:
        return not self.df[self.df["LEMMA"] == "існувати"].empty

    def _extract_goal_type(self) -> bool:
        if not self.df[self.df["LEMMA"].isin(["тип", "вид"])].empty:
            return True

        q_tokens = self.df[
            self.df["FORM"].str.lower().isin(["який", "яка", "яке", "які"])
        ]
        for _, qt in q_tokens.iterrows():
            next_token = self.df[self.df["ID"] == qt["ID"] + 1]
            if not next_token.empty and next_token.iloc[0]["LEMMA"] == "трикутник":
                return True
        return False

    def _extract_goal_by_question(self) -> Optional[str]:
        q_words = self.df[
            self.df["XPOS"].str.contains("Pq", na=False)
            | self.df["FORM"]
            .str.lower()
            .isin(
                ["яка", "який", "яким", "якого", "чому", "чи", "яке", "які", "скільки"]
            )
        ]

        known_props = set(self.figure.properties.keys())

        collection_props = {
            "сторона",
            "кут",
            "катет",
            "висота",
            "бісектриса",
            "медіана",
        }

        for _, q_word in q_words.iterrows():
            potential_goals = self.df[
                (self.df["ID"] > q_word["ID"])
                & (self.df["LEMMA"].isin(PROPERTY_LEMMAS))
            ]
            if not potential_goals.empty:
                lemma = potential_goals.iloc[0]["LEMMA"]
                if lemma not in known_props or lemma in collection_props:
                    return lemma

        return None

    def _extract_goal_by_verb(self) -> Optional[str]:
        verbs_to_check = TARGET_LEMMAS - {"існувати", "чому"}
        goal_verbs = self.df[self.df["LEMMA"].isin(verbs_to_check)]

        known_props = set(self.figure.properties.keys())
        collection_props = {
            "сторона",
            "кут",
            "катет",
            "висота",
            "бісектриса",
            "медіана",
        }

        for _, verb in goal_verbs.iterrows():
            deps = self.df[self.df["HEAD"] == verb["ID"]]
            for _, d in deps.iterrows():
                lemma = d["LEMMA"]
                if lemma in PROPERTY_LEMMAS:
                    if lemma not in known_props or lemma in collection_props:
                        return lemma
        return None
