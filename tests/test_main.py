from housing import main as housing_main


def test_main_runs_pipeline_in_correct_order(monkeypatch):
    # Arrange
    calls = []

    monkeypatch.setattr(
        housing_main,
        "run_uk_hpi_pipeline",
        lambda path: calls.append("hpi")
    )
    monkeypatch.setattr(
        housing_main,
        "run_pipr_pipeline",
        lambda path: calls.append("pipr")
    )
    monkeypatch.setattr(
        housing_main,
        "run_ashe_pipeline",
        lambda earnings_path, cv_path: calls.append("ashe")
    )
    monkeypatch.setattr(
        housing_main,
        "run_housing_market_pipeline",
        lambda: calls.append("housing_market"),
    )
    monkeypatch.setattr(
        housing_main,
        "run_rental_affordability_pipeline",
        lambda: calls.append("rental_affordability"),
    )
    monkeypatch.setattr(
        housing_main,
        "initialise_database",
        lambda: calls.append("initialise_database"),
    )
    monkeypatch.setattr(
        housing_main,
        "load_gold_data_to_postgres",
        lambda: (2100, 395),
    )

    # Act
    housing_main.main()

    # Assert
    assert calls == [
        "hpi",
        "pipr",
        "ashe",
        "housing_market",
        "rental_affordability",
        "initialise_database",        
    ]
