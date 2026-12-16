from __future__ import annotations

import pytest

from app.mpower.mapping import Mapping, MappingError, _main
from app.mpower.mock import sample_opportunities


def test_default_mapping_query(mapping):
    q = mapping.query_params()
    cols = q["$select"].split(",")
    for c in (
        "opportunityid",
        "name",
        "estimatedvalue",
        "actualvalue",
        "estimatedclosedate",
        "statecode",
        "statuscode",
        "stepname",
        "msdyn_forecastcategory",
        "_ownerid_value",
        "mi_fuamillions",
        "mi_marginbps",
        "mi_mandatetype",
        "mi_platform",
        "mi_licensee",
        "mi_targetgolive",
        "mi_partnerportalname",
    ):
        assert c in cols
    assert not any("/" in c for c in cols)  # lookups come through $expand, not $select
    assert q["$filter"] == "(statecode ne 2) and (mi_productline eq 'Managed accounts')"
    assert q["$expand"].startswith("parentaccountid(")
    assert mapping.owned_fields == ["name", "partner", "lic", "type", "plat", "fua", "bps", "goLive", "owner"]
    assert set(mapping.outbound) == {
        "mi_onboardingstage",
        "mi_onboardingstagename",
        "mi_gatestatus",
        "mi_lastgateapproved",
        "mi_projectedgolive",
        "mi_onboardingurl",
    }


def test_to_engine_sample_record(mapping):
    r = mapping.to_engine(sample_opportunities()[0])
    assert r.mpower_id == "5a1e0001-0000-4000-8000-000000000001"
    assert r.owned == {
        "name": "Finlinx Wealth",
        "partner": "Finlinx Wealth",
        "lic": "FYG Planners (AR)",
        "type": "Bespoke SMA",
        "plat": None,
        "fua": 600,
        "bps": 10,
        "goLive": "2027-03-31",
        "owner": "Travis Grant",
    }
    assert r.create_only == {"loc": "Mackay"}
    assert r.metadata["estimatedValue"] == 600000 and r.metadata["state"] == "Open"


def test_partner_falls_back_to_account_and_dates_fall_back(mapping):
    rec = sample_opportunities()[2]
    rec["mi_partnerportalname"] = ""
    rec["mi_targetgolive"] = None
    rec["estimatedclosedate"] = "2027-05-01T00:00:00Z"
    r = mapping.to_engine(rec)
    assert r.owned["partner"] == "Chesterfields Financial Services"  # parentaccountid/name
    assert r.owned["goLive"] == "2027-05-01"


@pytest.mark.parametrize(
    "field,value,msg",
    [
        ("mi_fuamillions", "lots", "not a number"),
        ("mi_marginbps", -3, "negative"),
        ("mi_targetgolive", "next March", "not a date"),
        ("mi_mandatetype@OData.Community.Display.V1.FormattedValue", "Hedge fund", "not one of"),
        ("name", "  ", "name is blank"),
        ("opportunityid", None, "no opportunityid"),
    ],
)
def test_bad_values_raise(mapping, field, value, msg):
    rec = sample_opportunities()[0]
    rec[field] = value
    with pytest.raises(MappingError, match=msg):
        mapping.to_engine(rec)


def test_custom_column_names_without_code_changes():
    m = Mapping.from_dict(
        {
            "entity_set": "opportunities",
            "primary_key": "opportunityid",
            "filter": "statecode eq 0",
            "owned": {"name": {"column": "name"}, "fua": {"column": "cr7a1_funds_under_advice_m", "type": "number"}},
            "outbound": {"cr7a1_stage": "stage_number"},
        }
    )
    assert m.query_params()["$filter"] == "(statecode eq 0)"
    r = m.to_engine({"opportunityid": "x", "name": "Acme", "cr7a1_funds_under_advice_m": "250.5"})
    assert r.owned == {"name": "Acme", "fua": 250.5}
    assert m.to_mpower({"stage_number": 3}) == {"cr7a1_stage": 3}


def test_invalid_mapping_files_are_rejected():
    with pytest.raises(ValueError, match="unknown engine values"):
        Mapping.from_dict({"owned": {"name": {"column": "name"}}, "outbound": {"x": "revenue"}})
    with pytest.raises(ValueError, match="`name` field is required"):
        Mapping.from_dict({"owned": {"fua": {"column": "f", "type": "number"}}})
    with pytest.raises(ValueError, match="unknown type"):
        Mapping.from_dict({"owned": {"name": {"column": "name", "type": "money"}}})


def test_check_cli(capsys):
    assert _main(["mapping", "--check"]) == 0
    out = capsys.readouterr().out
    assert "PLACEHOLDER columns" in out and "mi_fuamillions" in out
