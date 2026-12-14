import pandas as pd
import pytest

from housing.pipeline import run_pipr_pipeline, run_uk_hpi_pipeline


def test_run_uk_hpi_pipeline(tmp_path, monkeypatch):
    source_path = tmp_path / "uk_house_price_index.xlsx"

    source_df = pd.DataFrame(
        {
            "Time period": ["Jan 2025", "Feb 2025"],
            "United Kingdom": [100.1, 100.5],
            "England": [101.2, 101.6],
        }
    )

    source_df.to_excel(
        source_path,
        sheet_name="1",
        index=False,
        startrow=2,
    )

    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"

    monkeypatch.setattr(
        "housing.pipeline.BRONZE_DATA_DIR",
        bronze_dir
    )
    monkeypatch.setattr(
        "housing.pipeline.SILVER_DATA_DIR",
        silver_dir,
    )

    result = run_uk_hpi_pipeline(source_path)

    bronze_path = bronze_dir / "uk_hpi" / source_path.name
    silver_path = silver_dir / "uk_hpi" / "uk_hpi_indices.parquet"

    assert result == silver_path
    assert bronze_path.exists()
    assert silver_path.exists()

    stored_df = pd.read_parquet(silver_path)

    assert len(stored_df) == 4
    assert list(stored_df.columns) == [
        "reference_date",
        "area_name",
        "price_index",
        "observation_status",
    ]

    assert stored_df["area_name"].nunique() == 2
    assert not stored_df.isna().any().any()



def test_pipeline_rejects_invalid_data(tmp_path, monkeypatch):
    source_path = tmp_path / "uk_house_price_index.xlsx"

    source_df = pd.DataFrame(
        {
            "Time period": ["Jan 2025", "Feb 2025"],
            "United Kingdom": [100.1, -5.0],
            "England": [101.2, 101.6],
        }
    )

    source_df.to_excel(
        source_path,
        sheet_name="1",
        index=False,
        startrow=2,
    )

    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"

    monkeypatch.setattr("housing.pipeline.BRONZE_DATA_DIR", bronze_dir)

    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)

    with pytest.raises(ValueError, match="greater than zero"):
        run_uk_hpi_pipeline(source_path)

    silver_path = silver_dir / "uk_hpi" / "uk_hpi_indices.parquet"

    assert not silver_path.exists()


def test_run_pipr_timeline(tmp_path, monkeypatch):
    source_path = tmp_path / "ons_private_rent_index.xlsx"

    source_df = pd.DataFrame({
        "Time period": ["Jan 2025"],
        "Area code": ["E07000244"],
        "Area name": ["Preston"],
        "Region or country name": ["North West"],
    })

    categories = {
        "": [100.5],
        " one bed": [95.2],
        " two bed": [98.4],
        " three bed": [102.1],
        " four or more bed": [105.3],
        " detached": [110.2],
        " semidetached": [103.5],
        " terraced": [99.8],
        " flat maisonette": [97.6],
    }

    for suffix, index_value in categories.items():
        source_df[f"Index{suffix}"] = index_value
        source_df[f"Monthly change{suffix}"] = [0.5]
        source_df[f"Annual change{suffix}"] = [3.2]
        source_df[f"Rental price{suffix}"] = [950.0]

    source_df.to_excel(
        source_path,
        sheet_name="Table 1",
        index=False,            startrow=2,
        )
    
    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"
    
    monkeypatch.setattr("housing.pipeline.BRONZE_DATA_DIR", bronze_dir)
    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)
    
    result = run_pipr_pipeline(source_path)
    
    bronze_path = bronze_dir / "pipr" / source_path.name
    silver_path = silver_dir / "pipr" / "pipr_data.parquet"
    
    assert result == silver_path
    assert bronze_path.exists()
    assert silver_path.exists()
    
    stored_df = pd.read_parquet(silver_path)
    
    assert len(stored_df) == 9
    assert "property_category" in stored_df.columns
    assert stored_df["property_category"].nunique() == 9
    assert not stored_df.empty


def test_pipr_pipeline_rejects_invalid_data(tmp_path, monkeypatch):
    source_path = tmp_path / "ons_private_rent_index.xlsx"

    source_df = pd.DataFrame({
        "Time period": ["Jan 2025"],
        "Area code": ["E07000244"],
        "Area name": ["Preston"],
        "Region or country name": ["North West"],
    })

    categories = {
        "": [100.5],
        " one bed": [95.2],
        " two bed": [98.4],
        " three bed": [102.1],
        " four or more bed": [105.3],
        " detached": [110.2],
        " semidetached": [103.5],
        " terraced": [99.8],
        " flat maisonette": [97.6],
    }

    for suffix, index_value in categories.items():
        source_df[f"Index{suffix}"] = index_value
        source_df[f"Monthly change{suffix}"] = [0.5]
        source_df[f"Annual change{suffix}"] = [3.2]
        source_df[f"Rental price{suffix}"] = [950.0]
        source_df["Index"] = [100.5]
        source_df["Index status"] = ["unknown"]

    source_df.to_excel(
        source_path,
        sheet_name="Table 1",
        index=False,
        startrow=2,
    )
    
    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"
    
    monkeypatch.setattr("housing.pipeline.BRONZE_DATA_DIR", bronze_dir)
    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)

    def reject_data(df):
        raise ValueError("Invalid PIPR data.")    
    
    monkeypatch.setattr("housing.pipeline.validate_pipr_data", reject_data)

    with pytest.raises(ValueError, match="Invalid PIPR data"):
        run_pipr_pipeline(source_path)

    silver_path = silver_dir / "pipr" / "pipr_data.parquet"

    assert not silver_path.exists()