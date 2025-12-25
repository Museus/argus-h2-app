from argus.parsing.familiars import build_familiar_data


def test_no_familiar():
    input_data: dict[str, str] = {}
    expected_result = "NOFAMILIARS"
    result = build_familiar_data(input_data, [])
    assert result == expected_result
