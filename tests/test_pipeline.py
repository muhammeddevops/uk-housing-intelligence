import pandas as pd
import pytest

from housing.pipeline import (
    run_ashe_pipeline,
    run_housing_market_pipeline,
    run_pipr_pipeline,
    run_rental_affordability_pipeline,
    run_uk_hpi_pipeline,
)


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
        "area_code",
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


def test_run_pipr_pipeline(tmp_path, monkeypatch):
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


def test_run_ashe_pipeline(tmp_path, monkeypatch):
    earnings_source_path = tmp_path / "ashe_earnings.xlsx"
    cv_source_path = tmp_path / "ashe_cv.xlsx"


    earnings_df = pd.DataFrame({
        "Description": ["Lancaster", "Preston"],
        "Code": ["E07000121", "E07000123"],
        "Median": [700.0, 720.0],
        "Mean": [800.0, 820.0],
    })

    cv_df = pd.DataFrame({
        "Description": ["Lancaster", "Preston"],
        "Code": ["E07000121", "E07000123"],
        "Median": [4.0, 6.0],
        "Mean": [3.0, 4.0],
    })

    percentiles = [10, 20, 25, 30, 40, 60, 70, 75, 80, 90]

    for percentile in percentiles:
        earnings_df[percentile] = [500.0, 520.0]
        cv_df[percentile] = [4.0, 5.0]

    earnings_df.to_excel(
        earnings_source_path,
        sheet_name="Full-Time",
        index=False,
        startrow=4,
    )

    cv_df.to_excel(
        cv_source_path,
        sheet_name="Full-Time",
        index=False,
        startrow=4,
    )

    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"


    monkeypatch.setattr("housing.pipeline.BRONZE_DATA_DIR", bronze_dir)
    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)

    result = run_ashe_pipeline(earnings_source_path, cv_source_path)

    bronze_earnings_path = bronze_dir / "ashe" / earnings_source_path.name
    bronze_cv_path = bronze_dir / "ashe" / cv_source_path.name

    silver_path = silver_dir / "ashe" / "ashe_earnings.parquet"

    assert result == silver_path
    assert bronze_earnings_path.exists()
    assert bronze_cv_path.exists()
    assert silver_path.exists()

    stored_df = pd.read_parquet(silver_path)

    assert len(stored_df) == 2
    assert list(stored_df.columns) == [
        "area_name",
        "area_code",
        "median_earnings",
        "median_cv",
        "median_status",
        "mean_earnings",
        "mean_cv",
        "mean_status",      
    ]
    assert stored_df["area_name"].tolist() == ["Lancaster", "Preston"]


def test_ashe_pipeline_rejects_invalid_data(tmp_path, monkeypatch):
    earnings_source_path = tmp_path / "ashe_earnings.xlsx"
    cv_source_path = tmp_path / "ashe_cv.xlsx"

    earnings_df = pd.DataFrame({
        "Description": ["Lancaster"],
        "Code": ["E07000121"],
        "Median": [700.0],
        "Mean": [800.0]
    })

    cv_df = pd.DataFrame({
        "Description": ["Lancaster"],
        "Code": ["E07000121"],
        "Median": [4.0],
        "Mean": [3.0],
    })

    percentiles = [10, 20, 25, 30, 40, 60, 70, 75, 80, 90]

    for percentile in percentiles:
        earnings_df[percentile] = [500.0]
        cv_df[percentile] = [4.0]

    earnings_df.to_excel(
        earnings_source_path,
        sheet_name="Full-Time",
        index=False,
        startrow=4,
    )

    cv_df.to_excel(
        cv_source_path,
        sheet_name="Full-Time",
        index=False,
        startrow=4,
    )

    bronze_dir = tmp_path / "bronze"
    silver_dir = tmp_path / "silver"

    monkeypatch.setattr("housing.pipeline.BRONZE_DATA_DIR", bronze_dir)
    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)

    def reject_data(df):
        raise ValueError("Invalid ASHE data.")

    monkeypatch.setattr("housing.pipeline.validate_ashe_data", reject_data)

    with pytest.raises(ValueError, match="Invalid ASHE data."):
        run_ashe_pipeline(earnings_source_path, cv_source_path)

    silver_path = silver_dir / "ashe" / "ashe_earnings.parquet"

    assert not silver_path.exists()


def test_run_housing_market_pipeline(tmp_path, monkeypatch):
    silver_dir = tmp_path / "silver"
    gold_dir = tmp_path / "gold"

    hpi_dir = silver_dir / "uk_hpi"
    pipr_dir = silver_dir / "pipr"

    hpi_dir.mkdir(parents=True)
    pipr_dir.mkdir(parents=True)

    hpi_df = pd.DataFrame({
        "reference_date": pd.to_datetime(["2025-01-01", "2025-02-01"]),
        "area_code": ["E07000121", "E07000121"],
        "area_name": ["Lancaster", "Lancaster"],
        "price_index": [120.5, 121.0],
        "observation_status": ["available", "available"],        
    })

    pipr_df = pd.DataFrame({
                "reference_date": pd.to_datetime(["2025-01-01", "2025-02-01"]),
        "area_code": ["E07000121", "E07000121"],
        "property_category": ["overall", "overall"],
        "index": [110.5, 111.0],
        "rental_price": [750.0, 755.0],
        "index_status": ["available", "available"],
        "rental_price_status": ["available", "available"],
        "monthly_change": [0.5, 0.7],
        "annual_change": [3.2, 3.5],
        "monthly_change_status": ["available", "available"],
        "annual_change_status": ["available", "available"],
    })

    hpi_path = hpi_dir / "uk_hpi_indices.parquet"
    pipr_path = pipr_dir / "pipr_data.parquet"

    hpi_df.to_parquet(hpi_path, index=False)
    pipr_df.to_parquet(pipr_path, index=False)

    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)
    monkeypatch.setattr("housing.pipeline.GOLD_DATA_DIR", gold_dir)

    result = run_housing_market_pipeline()

    gold_path = gold_dir / "housing_market" / "housing_market.parquet"

    assert result == gold_path
    assert gold_path.exists()

    stored_df = pd.read_parquet(gold_path)

    assert len(stored_df) == 2
    assert stored_df["area_code"].nunique() == 1
    assert stored_df["area_name"].tolist() == ["Lancaster", "Lancaster"]
    assert stored_df["house_price_index"].tolist() == [120.5, 121.0]
    assert stored_df["rental_price"].tolist() == [750.0, 755.0]
    assert not stored_df.duplicated(["area_code", "reference_date"]).any()



def test_run_rental_affordability_pipeline(tmp_path, monkeypatch):
    silver_dir = tmp_path / "silver"
    gold_dir = tmp_path / "gold"

    ashe_dir = silver_dir / "ashe"
    pipr_dir = silver_dir / "pipr"

    ashe_dir.mkdir(parents=True)
    pipr_dir.mkdir(parents=True)

    ashe_df = pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002"],
            "area_name": ["North East", "North West"],
            "median_earnings": [600, 650],            
        }
    )

    pipr_df = pd.DataFrame(
        {
            "area_code": ["E12000001", "E12000002"],
            "property_category": ["overall", "overall"],
            "reference_date": pd.to_datetime(
                ["2026-09-01", "2026-09-01"]
            ),
            "rental_price": [700, 750],            
        }
    )

    ashe_df.to_parquet(ashe_dir / "ashe_earnings.parquet")
    pipr_df.to_parquet(pipr_dir / "pipr_data.parquet")

    monkeypatch.setattr("housing.pipeline.SILVER_DATA_DIR", silver_dir)
    monkeypatch.setattr("housing.pipeline.GOLD_DATA_DIR", gold_dir)

    output_path = run_rental_affordability_pipeline()

    assert output_path.exists()

    result = pd.read_parquet(output_path)

    assert len(result) == 2
    assert result["area_code"].tolist() == ["E12000001", "E12000002"]
    assert result["monthly_rent"].tolist() == [700, 750]
