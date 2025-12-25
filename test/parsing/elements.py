from argus.parsing.elements import build_elemental_data
import pytest


def test_no_elements():
    input_data: dict[str, int] = {}
    expected_result = "NOELEMENTS"
    result = build_elemental_data(input_data)
    assert result == expected_result


def test_single_valid_element():
    input_data = {
        "Fire": 1,
    }
    expected_result = "Fire:1"
    result = build_elemental_data(input_data)
    assert result == expected_result


def test_multiple_valid_elements():
    input_data = {"Fire": 1, "Air": 2, "Earth": 3, "Water": 4, "Aether": 5}
    expected_result = "Fire:1;;Air:2;;Earth:3;;Water:4;;Aether:5"
    result = build_elemental_data(input_data)
    assert result == expected_result


def test_single_invalid_element():
    input_data = {
        "Onion": 1,
    }
    with pytest.raises(ValueError):
        build_elemental_data(input_data)


def test_multiple_invalid_elements():
    input_data = {
        "Onion": 1,
        "Potato": 2,
    }
    with pytest.raises(ValueError):
        build_elemental_data(input_data)


def test_mixed_valid_invalid_elements():
    input_data = {
        "Fire": 1,
        "Onion": 1,
    }
    with pytest.raises(ValueError):
        build_elemental_data(input_data)
