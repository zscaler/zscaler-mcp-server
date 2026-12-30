"""Tests for ZPA helper functions in zscaler_mcp.common.zpa_helpers."""

import pytest

from zscaler_mcp.common.zpa_helpers import convert_v2_to_sdk_format


def test_convert_v2_to_sdk_format_flat_operand_dicts_values():
    """Flat operand dicts without an operands wrapper are converted, not dropped."""
    flat = [
        {"object_type": "app", "values": ["72058304855090128"]},
        {"object_type": "scim_group", "values": [["idp-1", "group-a"]]},
    ]
    assert convert_v2_to_sdk_format(flat) == [
        ("app", ["72058304855090128"]),
        ("scim_group", [["idp-1", "group-a"]]),
    ]


def test_convert_v2_to_sdk_format_flat_operand_dicts_entry_values_and_lhs_rhs():
    """Flat operand dicts support camelCase objectType, entryValues, and lhs/rhs."""
    flat = [
        {
            "operator": "AND",
            "objectType": "scim_group",
            "entryValues": [{"lhs": "idp-1", "rhs": "group-a"}],
        },
        {"object_type": "saml", "lhs": "attr-1", "rhs": "val-1"},
    ]
    assert convert_v2_to_sdk_format(flat) == [
        ("AND", ("scim_group", [("idp-1", "group-a")])),
        ("saml", "attr-1", "val-1"),
    ]


def test_convert_v2_to_sdk_format_wrapped_operands_unchanged():
    """Standard v2 wrapped condition dicts continue to convert identically."""
    wrapped = [
        {
            "operator": "OR",
            "operands": [
                {"object_type": "APP", "values": ["123"]},
                {"objectType": "platform", "entryValues": [{"lhs": "macos", "rhs": "true"}]},
            ],
        }
    ]
    assert convert_v2_to_sdk_format(wrapped) == [
        ("app", ["123"]),
        ("platform", [("macos", "true")]),
    ]


@pytest.mark.parametrize(
    "invalid_conditions",
    [
        [{"unexpected": "shape"}],
        [{"operator": "OR", "operands": []}],
        [{"object_type": "app", "values": []}],
        [{"object_type": ""}],
    ],
)
def test_convert_v2_to_sdk_format_non_empty_dict_list_never_returns_empty(invalid_conditions):
    """Non-empty dict input that produces no conditions raises ValueError instead of []."""
    with pytest.raises(ValueError, match="No valid conditions"):
        convert_v2_to_sdk_format(invalid_conditions)


def test_convert_v2_to_sdk_format_empty_input_returns_empty():
    """Explicitly empty or None input still returns []."""
    assert convert_v2_to_sdk_format([]) == []
    assert convert_v2_to_sdk_format(None) == []
