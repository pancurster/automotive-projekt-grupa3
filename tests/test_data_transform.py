# pylint: disable=C0114,C0116
import pandas as pd

from automotive.data_transform import DropDuplicates


def test_drops_duplicates_by_selected_column():
    frame = pd.DataFrame(
        {
            "Serial Number": ["A", "A", "B", "C"],
            "Value": [1, 2, 3, 4],
        }
    )

    result = DropDuplicates(column="Serial Number").fit_transform(frame)

    assert result.equals(frame.iloc[[1, 2, 3]])


def test_rejects_unknown_selected_column():
    frame = pd.DataFrame({"Serial Number": ["A", "B"]})

    try:
        DropDuplicates(column="Unknown").fit(frame)
    except KeyError as error:
        assert "Unknown" in str(error)
    else:
        raise AssertionError("Expected KeyError for unknown column")
