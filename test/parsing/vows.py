from argus.parsing.vows import build_vow_data
import pytest


def test_no_vows():
    input_data = {
        "EnemyDamageShrineUpgrade": 0,
        "EnemyHealthShrineUpgrade": 0,
        "EnemyShieldShrineUpgrade": 0,
        "EnemySpeedShrineUpgrade": 0,
        "EnemyCountShrineUpgrade": 0,
        "NextBiomeEnemyShrineUpgrade": 0,
        "EnemyRespawnShrineUpgrade": 0,
        "EnemyEliteShrineUpgrade": 0,
        "HealingReductionShrineUpgrade": 0,
        "ShopPricesShrineUpgrade": 0,
        "MinibossCountShrineUpgrade": 0,
        "BoonSkipShrineUpgrade": 0,
        "BiomeSpeedShrineUpgrade": 0,
        "LimitGraspShrineUpgrade": 0,
        "BoonManaReserveShrineUpgrade": 0,
        "BanUnpickedBoonsShrineUpgrade": 0,
        "BossDifficultyShrineUpgrade": 0,
    }
    expected_result = "NOVOWS"
    result = build_vow_data(input_data)
    assert result == expected_result


def test_single_valid_vow():
    input_data = {
        "EnemyDamageShrineUpgrade": 1,
        "EnemyHealthShrineUpgrade": 0,
        "EnemyShieldShrineUpgrade": 0,
        "EnemySpeedShrineUpgrade": 0,
        "EnemyCountShrineUpgrade": 0,
        "NextBiomeEnemyShrineUpgrade": 0,
        "EnemyRespawnShrineUpgrade": 0,
        "EnemyEliteShrineUpgrade": 0,
        "HealingReductionShrineUpgrade": 0,
        "ShopPricesShrineUpgrade": 0,
        "MinibossCountShrineUpgrade": 0,
        "BoonSkipShrineUpgrade": 0,
        "BiomeSpeedShrineUpgrade": 0,
        "LimitGraspShrineUpgrade": 0,
        "BoonManaReserveShrineUpgrade": 0,
        "BanUnpickedBoonsShrineUpgrade": 0,
        "BossDifficultyShrineUpgrade": 0,
    }
    expected_result = "1;;EnemyDamageShrineUpgrade"
    result = build_vow_data(input_data)
    assert result == expected_result


def test_multiple_valid_vows():
    input_data = {
        "EnemyDamageShrineUpgrade": 1,
        "EnemyHealthShrineUpgrade": 0,
        "EnemyShieldShrineUpgrade": 0,
        "EnemySpeedShrineUpgrade": 0,
        "EnemyCountShrineUpgrade": 0,
        "NextBiomeEnemyShrineUpgrade": 0,
        "EnemyRespawnShrineUpgrade": 2,
        "EnemyEliteShrineUpgrade": 0,
        "HealingReductionShrineUpgrade": 0,
        "ShopPricesShrineUpgrade": 0,
        "MinibossCountShrineUpgrade": 0,
        "BoonSkipShrineUpgrade": 0,
        "BiomeSpeedShrineUpgrade": 0,
        "LimitGraspShrineUpgrade": 0,
        "BoonManaReserveShrineUpgrade": 0,
        "BanUnpickedBoonsShrineUpgrade": 0,
        "BossDifficultyShrineUpgrade": 0,
    }
    expected_result = "1;;EnemyDamageShrineUpgrade 2;;EnemyRespawnShrineUpgrade"
    result = build_vow_data(input_data)
    assert result == expected_result


def test_sparse_valid_vows():
    input_data = {
        "EnemyDamageShrineUpgrade": 1,
        "EnemyHealthShrineUpgrade": 2,
    }
    expected_result = "1;;EnemyDamageShrineUpgrade 2;;EnemyHealthShrineUpgrade"
    result = build_vow_data(input_data)
    assert result == expected_result


def test_single_invalid_vows():
    input_data = {
        "Onion": 1,
    }
    with pytest.raises(ValueError):
        build_vow_data(input_data)


def test_multiple_invalid_vows():
    input_data = {
        "Onion": 1,
        "Potato": 2,
    }
    with pytest.raises(ValueError):
        build_vow_data(input_data)


def test_mixed_valid_invalid_vows():
    input_data = {
        "EnemyDamageShrineUpgrade": 1,
        "Onion": 1,
    }
    with pytest.raises(ValueError):
        build_vow_data(input_data)


def test_vows_out_of_range():
    input_data = {
        "EnemyDamageShrineUpgrade": 5,  # Out of valid range (0-3)
    }
    with pytest.raises(ValueError):
        build_vow_data(input_data)
