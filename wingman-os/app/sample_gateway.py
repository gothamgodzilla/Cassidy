# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""In-memory sample data used when Supabase secrets are not bound."""

from app.catalog import GOLDEN_HOUR_MIX, GOLDEN_HOUR_MIX_ID, get_mix_catalog_entry
from app.exceptions import DuplicateVoteError, MixNotFoundError
from app.models import MixRanking
from app.services import CastVoteResult

SAMPLE_PLUS_MEMBERS = {"plus-user", "matryxx", "berko"}

SAMPLE_MIXES = {
    GOLDEN_HOUR_MIX_ID: {
        "title": GOLDEN_HOUR_MIX["title"],
        "vote_count": 677,
        "djs": list(GOLDEN_HOUR_MIX["djs"]),
    },
    "night-drive-melodic": {
        "title": "Night Drive Melodic Techno",
        "vote_count": 214,
        "djs": ["MATRYXX"],
    },
}


class SampleMixVotingGateway:
    """Local stand-in for Supabase. Votes are process-local sample data."""

    def __init__(self) -> None:
        self.members = set(SAMPLE_PLUS_MEMBERS)
        self.votes: set[tuple[str, str]] = set()
        self.counts = {mix_id: int(info["vote_count"]) for mix_id, info in SAMPLE_MIXES.items()}

    def _rankings(self) -> list[MixRanking]:
        ordered = sorted(self.counts.items(), key=lambda item: (-item[1], item[0]))
        rankings: list[MixRanking] = []
        for index, (mix_id, count) in enumerate(ordered, start=1):
            info = SAMPLE_MIXES.get(mix_id, {})
            rankings.append(
                MixRanking(
                    rank=index,
                    mix_id=mix_id,
                    title=str(info.get("title") or mix_id),
                    vote_count=count,
                    djs=list(info.get("djs") or []),
                    live_sessions=["friday", "saturday"],
                )
            )
        return rankings

    async def has_active_mangasm_plus(self, user_id: str) -> bool:
        return user_id.lower() in self.members

    async def cast_mix_vote(self, user_id: str, mix_id: str) -> CastVoteResult:
        if mix_id not in self.counts:
            raise MixNotFoundError("mix_id is not a Friday/Saturday live mix", user_id=user_id, mix_id=mix_id)
        key = (user_id, mix_id)
        if key in self.votes:
            raise DuplicateVoteError(
                user_id=user_id,
                mix_id=mix_id,
                vote_count=self.counts[mix_id],
                rankings=self._rankings(),
            )
        self.votes.add(key)
        self.counts[mix_id] += 1
        return CastVoteResult(
            vote_count=self.counts[mix_id],
            rankings=self._rankings(),
            mix=get_mix_catalog_entry(mix_id),
        )

    async def aclose(self) -> None:
        return None
