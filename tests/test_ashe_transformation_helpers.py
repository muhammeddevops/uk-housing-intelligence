import pandas as pd
import pytest

from housing.transformation.ashe import convert_measurement_to_numeric


def test_convert_measurement_to_numeric_converts_numeric_values():
    series = pd.Series(["811.2", "741.8", "987.8"])


    result = convert_measurement_to_numeric(series)

    expected = pd.Series([811.2, 741.8, 987.8])

    pd.testing.assert_series_equal(result, expected)



def test_convert_measurement_to_numeric_converts_x_to_missing():
    series = pd.Series(["811.2", "x", "282"])

    result = convert_measurement_to_numeric(series)

    expected = pd.Series([811.2, float("nan"), 282])

    pd.testing.assert_series_equal(result, expected)


def test_convert_measurement_to_numeric_raises_error_for_unexpected_marker():
    series = pd.Series(["811.2", "..", "987.8"])

    with pytest.raises(ValueError):
        convert_measurement_to_numeric(series)

