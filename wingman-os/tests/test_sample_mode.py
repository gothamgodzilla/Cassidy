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

"""Sample-data mode used when Supabase secrets are not bound."""

from fastapi.testclient import TestClient

from app.catalog import GOLDEN_HOUR_MIX_ID
from app.config import clear_settings_cache
from app.engine import LiveMixVotingEngine, set_engine
from app.main import app
from app.sample_gateway import SampleMixVotingGateway


def test_sample_gateway_records_plus_vote(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    clear_settings_cache()
    gateway = SampleMixVotingGateway()
    with TestClient(app) as client:
        set_engine(LiveMixVotingEngine(gateway))
        app.state.data_source = "sample"
        health = client.get("/api/v1/health")
        assert health.json()["data_source"] == "sample"
        response = client.post(
            "/api/v1/swarm/audio/vote",
            json={"user_id": "plus-user", "mix_id": GOLDEN_HOUR_MIX_ID},
        )
        assert response.status_code == 200
        assert response.json()["vote_count"] == 678
        blocked = client.post(
            "/api/v1/swarm/audio/vote",
            json={"user_id": "free-user", "mix_id": GOLDEN_HOUR_MIX_ID},
        )
        assert blocked.status_code == 403
